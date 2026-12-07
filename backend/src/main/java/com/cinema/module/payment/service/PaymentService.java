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
 * 写入支付流水后把订单置为已支付，积分累计、会员升级、累计消费
 * 全部由 t_order 的更新触发器完成，这里不重复计算。
 */
@Service
@RequiredArgsConstructor
public class PaymentService {

    private static final SecureRandom RANDOM = new SecureRandom();
    private static final DateTimeFormatter PAY_NO_TIME = DateTimeFormatter.ofPattern("yyyyMMddHHmmss");

    private final PaymentMapper paymentMapper;
    private final OrderService orderService;

    @Transactional(rollbackFor = Exception.class)
    public OrderVO pay(Long userId, PayDTO dto) {
        OrderVO order = orderService.detail(userId, dto.getOrderId());

        if (order.getStatus() != 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单当前状态不可支付");
        }
        if (order.getExpireTime().isBefore(LocalDateTime.now())) {
            throw new BizException(ErrorCode.ORDER_EXPIRED, "订单已超时，请重新下单");
        }

        insertPaymentWithRetry(order, dto.getChannel());

        // 状态变更后，积分与会员等级由数据库触发器处理
        orderService.markPaid(order.getId(), dto.getChannel());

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
}
