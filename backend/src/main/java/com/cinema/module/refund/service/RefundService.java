package com.cinema.module.refund.service;

import com.cinema.common.admin.AdminGuard;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.result.PageResult;
import com.cinema.module.order.service.OrderService;
import com.cinema.module.order.vo.OrderVO;
import com.cinema.module.refund.dto.RefundAuditDTO;
import com.cinema.module.refund.entity.Refund;
import com.cinema.module.refund.mapper.RefundMapper;
import com.cinema.module.refund.vo.RefundVO;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 退票业务。
 *
 * 规则 R-09：仅开场前 30 分钟可申请，每用户每月不超过 3 次。
 * 座位在审核通过后才释放（由 t_order 状态 1/4→5 的触发器完成），
 * 而不是提交申请时释放，避免恶意占座。
 */
@Service
@RequiredArgsConstructor
public class RefundService {

    private static final int REFUND_WINDOW_MINUTES = 30;
    private static final int MONTHLY_LIMIT = 3;
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final DateTimeFormatter NO_TIME = DateTimeFormatter.ofPattern("yyyyMMddHHmmss");

    private final RefundMapper refundMapper;
    private final OrderService orderService;

    /* ---------------- 用户申请退票 ---------------- */

    @Transactional(rollbackFor = Exception.class)
    public void apply(Long userId, Long orderId, String reason) {
        OrderVO order = orderService.detail(userId, orderId);

        if (order.getStatus() != 1) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "只有已支付订单可以申请退票");
        }
        LocalDateTime deadline = order.getStartTime().minusMinutes(REFUND_WINDOW_MINUTES);
        if (!LocalDateTime.now().isBefore(deadline)) {
            throw new BizException(ErrorCode.REFUND_TIME_EXCEEDED,
                    "已超过退票时间，需在开场前 30 分钟申请");
        }
        if (refundMapper.countMonthlyByUser(userId) >= MONTHLY_LIMIT) {
            throw new BizException(ErrorCode.REFUND_LIMIT_EXCEEDED, "本月退票次数已达上限（3 次）");
        }

        Refund refund = new Refund();
        refund.setRefundNo("R" + LocalDateTime.now().format(NO_TIME)
                + String.format("%04d", RANDOM.nextInt(10000)));
        refund.setOrderId(orderId);
        refund.setReason(reason == null || reason.isBlank() ? "用户申请退票" : reason);
        refund.setRefundAmount(order.getPayAmount());
        refund.setStatus(0);

        try {
            refundMapper.insert(refund);
        } catch (DuplicateKeyException e) {
            throw new BizException(ErrorCode.SYSTEM_ERROR, "退票单号生成失败，请重试");
        }

        // 订单已支付 -> 退款中，座位此时仍占用
        orderService.markRefunding(orderId, userId);
    }

    /* ---------------- 管理端审核 ---------------- */

    public PageResult<RefundVO> page(Integer status, Long cinemaId, Integer page, Integer size) {
        Long scope = AdminGuard.scopeCinemaId(cinemaId);
        int p = page == null || page < 1 ? 1 : page;
        int s = size == null || size < 1 ? 10 : Math.min(size, 100);

        long total = refundMapper.countByQuery(status, scope);
        if (total == 0) {
            return PageResult.of(0, p, s, List.of());
        }
        return PageResult.of(total, p, s, refundMapper.selectPage(status, scope, (p - 1) * s, s));
    }

    /**
     * 审核退票。业务流转全部由存储过程 sp_audit_refund 在数据库事务内完成：
     * 更新退票单、订单置为已退款、触发器释放座位、退回优惠券与积分。
     */
    @Transactional(rollbackFor = Exception.class)
    public void audit(Long adminId, Long refundId, RefundAuditDTO dto) {
        RefundVO vo = refundMapper.selectVOById(refundId);
        if (vo == null) {
            throw new BizException(ErrorCode.PARAM_INVALID, "退票申请不存在");
        }
        AdminGuard.requireCinemaAccess(vo.getCinemaId());

        Map<String, Object> params = new HashMap<>();
        params.put("refundId", refundId);
        params.put("adminId", adminId);
        params.put("result", dto.getResult());
        params.put("remark", dto.getRemark());

        refundMapper.callAuditRefund(params);

        Integer code = (Integer) params.get("code");
        String msg = (String) params.get("msg");
        if (code == null || code != 200) {
            throw new BizException(mapCode(code), msg == null ? "退票审核失败" : msg);
        }
    }

    private int mapCode(Integer code) {
        if (code == null) {
            return ErrorCode.SYSTEM_ERROR;
        }
        return switch (code) {
            case 404 -> ErrorCode.PARAM_INVALID;
            case 409 -> ErrorCode.ORDER_STATUS_INVALID;
            default -> ErrorCode.SYSTEM_ERROR;
        };
    }
}
