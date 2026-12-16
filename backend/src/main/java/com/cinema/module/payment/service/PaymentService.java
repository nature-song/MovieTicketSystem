package com.cinema.module.payment.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.order.service.OrderService;
import com.cinema.module.order.vo.OrderVO;
import com.cinema.module.payment.dto.PayDTO;
import com.cinema.module.payment.entity.Payment;
import com.cinema.module.payment.mapper.PaymentMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/**
 * 支付业务。
 *
 * 本项目不接入真实支付渠道，「确认支付」即视为渠道回调成功：
 * 写入支付流水后把订单置为已支付并生成取票码，积分累计、会员升级、
 * 累计消费全部由 t_order 的更新触发器完成，这里不重复计算。
 */
@Service
@RequiredArgsConstructor
public class PaymentService {

    private static final SecureRandom RANDOM = new SecureRandom();
    private static final DateTimeFormatter PAY_NO_TIME = DateTimeFormatter.ofPattern("yyyyMMddHHmmss");

    private final PaymentMapper paymentMapper;
    private final OrderService orderService;
    private final com.cinema.module.user.service.UserService userService;

    @Transactional(rollbackFor = Exception.class)
    public OrderVO pay(Long userId, PayDTO dto) {
        userService.assertActive(userId);
        // 先锁订单行：同一订单的并发支付排队执行，避免重复支付与 FK/更新死锁
        orderService.lockForPay(dto.getOrderId(), userId);
        OrderVO order = orderService.detail(userId, dto.getOrderId());

        if (order.getStatus() != 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单当前状态不可支付");
        }
        if (order.getExpireTime().isBefore(LocalDateTime.now())) {
            throw new BizException(ErrorCode.ORDER_EXPIRED, "锁座已超时，请重新下单");
        }

        insertPaymentWithRetry(order, dto.getChannel());
        markPaidWithPickupCode(order, dto.getChannel());

        return orderService.detail(userId, order.getId());
    }

    /** 支付流水号是唯一索引，随机部分撞号时重试 */
    private void insertPaymentWithRetry(OrderVO order, Integer channel) {
        for (int attempt = 1; attempt <= 3; attempt++) {
            Payment payment = new Payment();
            String payNo = "P" + LocalDateTime.now().format(PAY_NO_TIME)
                    + String.format("%04d", RANDOM.nextInt(10000));
            payment.setPayNo(payNo);
            payment.setOrderId(order.getId());
            payment.setChannel(channel);
            payment.setAmount(order.getPayAmount());
            payment.setStatus(1);
            payment.setTradeNo("MOCK" + payNo);
            payment.setPayTime(LocalDateTime.now());
            try {
                paymentMapper.insert(payment);
                return;
            } catch (DuplicateKeyException e) {
                // 换一个流水号重试
            }
        }
        throw new BizException(ErrorCode.SYSTEM_ERROR, "支付流水号生成失败，请重试");
    }

    /** 取票码在支付成功时生成，是唯一索引，撞号则换一个重试 */
    private void markPaidWithPickupCode(OrderVO order, Integer channel) {
        for (int attempt = 1; attempt <= 3; attempt++) {
            String code = String.format("%08d", RANDOM.nextInt(100_000_000));
            try {
                orderService.markPaid(order.getId(), channel, code);
                return;
            } catch (DuplicateKeyException e) {
                // 取票码撞号，换一个重试
            }
        }
        throw new BizException(ErrorCode.SYSTEM_ERROR, "取票码生成失败，请重试");
    }
}
