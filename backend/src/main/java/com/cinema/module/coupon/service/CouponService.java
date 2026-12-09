package com.cinema.module.coupon.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.coupon.mapper.CouponMapper;
import com.cinema.module.coupon.vo.CouponTemplateVO;
import com.cinema.module.coupon.vo.UserCouponVO;
import com.cinema.module.schedule.vo.ScheduleVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.List;

/**
 * 优惠券。
 *
 * 规则 R-13：单笔订单最多使用一张券，由入参只接受一个券 ID 保证。
 * 规则 R-06：实付 = 会员折后价 − 券抵扣，且不低于 0。
 */
@Service
@RequiredArgsConstructor
public class CouponService {

    private final CouponMapper couponMapper;

    /**
     * 查询用户优惠券。查询前先做两件事：
     * 1. 把已过期未使用的券置为已过期；
     * 2. 把已绑定「已取消」订单的券返还，避免券被永久占用。
     */
    public List<UserCouponVO> list(Long userId, Integer status) {
        couponMapper.expireOverdue(userId);
        couponMapper.releaseCancelled(userId);
        return couponMapper.selectUserCoupons(userId, status);
    }

    /**
     * 校验优惠券并计算抵扣金额。
     *
     * @param afterMemberDiscount 会员折后金额，折扣券以它为基数
     * @return 抵扣金额，不会超过折后金额
     */
    public BigDecimal calculate(Long userId, Long userCouponId, ScheduleVO schedule,
                                BigDecimal afterMemberDiscount) {
        couponMapper.releaseCancelled(userId);

        UserCouponVO coupon = couponMapper.selectUserCoupon(userId, userCouponId);
        if (coupon == null) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "优惠券不存在");
        }
        if (coupon.getStatus() != 0) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "优惠券已使用或已过期");
        }

        LocalDateTime now = LocalDateTime.now();
        if (now.isBefore(coupon.getValidStart()) || now.isAfter(coupon.getValidEnd())) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "优惠券不在有效期内");
        }

        if (coupon.getScopeType() != null && coupon.getScopeType() == 1
                && coupon.getMovieId() != null
                && !coupon.getMovieId().equals(schedule.getMovieId())) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "该券仅限指定影片使用");
        }

        BigDecimal threshold = coupon.getMinAmount() == null ? BigDecimal.ZERO : coupon.getMinAmount();
        if (afterMemberDiscount.compareTo(threshold) < 0) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE,
                    "订单金额未达到优惠券使用门槛（满 " + threshold.stripTrailingZeros().toPlainString() + " 元）");
        }

        BigDecimal amount;
        if (coupon.getCouponType() != null && coupon.getCouponType() == 2) {
            BigDecimal rate = coupon.getDiscountRate() == null ? BigDecimal.ONE : coupon.getDiscountRate();
            amount = afterMemberDiscount
                    .multiply(BigDecimal.ONE.subtract(rate))
                    .setScale(2, RoundingMode.HALF_UP);
        } else {
            amount = coupon.getFaceValue() == null ? BigDecimal.ZERO : coupon.getFaceValue();
        }

        // 立减与满减不超过应付金额，折扣券按比例计算天然不会超
        if (amount.compareTo(afterMemberDiscount) > 0) {
            amount = afterMemberDiscount;
        }
        return amount;
    }

    /* ---------------- 领券中心 ---------------- */

    /** 可领取的券模板列表，带当前用户是否已领取的标记 */
    public List<CouponTemplateVO> claimable(Long userId) {
        return couponMapper.selectClaimable(userId);
    }

    /**
     * 领取优惠券。同一券模板每人限领一张（由 uk_user_coupon 唯一索引兜底），
     * 库存用带条件的 UPDATE 扣减，避免超发。
     */
    @Transactional(rollbackFor = Exception.class)
    public void claim(Long userId, Long couponId) {
        CouponTemplateVO template = couponMapper.selectTemplate(couponId);
        if (template == null) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "优惠券不存在");
        }

        LocalDateTime now = LocalDateTime.now();
        if (now.isBefore(template.getValidStart()) || now.isAfter(template.getValidEnd())) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "该优惠券不在领取时间");
        }
        if (couponMapper.countUserCoupon(userId, couponId) > 0) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "该优惠券已经领取过");
        }
        if (couponMapper.decreaseRemain(couponId) == 0) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "该优惠券已被领完");
        }

        try {
            couponMapper.insertUserCoupon(userId, couponId);
        } catch (org.springframework.dao.DuplicateKeyException e) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "该优惠券已经领取过");
        }
    }

    /** 下单成功后占券，失败说明券已被并发占用 */
    @Transactional(rollbackFor = Exception.class)
    public void markUsed(Long userCouponId, Long orderId) {
        if (couponMapper.markUsed(userCouponId, orderId) == 0) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "优惠券已被使用，请重新选择");
        }
    }

    /** 订单取消时返还 */
    public void releaseByOrderId(Long orderId) {
        couponMapper.releaseByOrderId(orderId);
    }
}
