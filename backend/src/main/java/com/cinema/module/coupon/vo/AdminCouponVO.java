package com.cinema.module.coupon.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 管理端优惠券模板，含领取与核销统计。
 */
@Data
public class AdminCouponVO {
    private Long id;
    private String couponNo;
    private String name;
    /** 1 满减 / 2 折扣 / 3 立减 */
    private Integer couponType;
    private BigDecimal faceValue;
    private BigDecimal discountRate;
    private BigDecimal minAmount;
    private LocalDateTime validStart;
    private LocalDateTime validEnd;
    private Integer totalQty;
    private Integer remainQty;
    /** 0 全场通用 / 1 指定影片 */
    private Integer scopeType;
    private Long movieId;
    private String movieTitle;
    private Integer status;
    private LocalDateTime createdAt;

    /** 已领取数量（含已使用、已过期） */
    private Integer claimedCount;
    /** 已使用数量 */
    private Integer usedCount;
    /** 已过期数量（含到期但仍为未使用状态的） */
    private Integer expiredCount;
    /** 未使用且仍在有效期内的数量 */
    private Integer unusedCount;
    /** 已支付 / 已完成订单带来的优惠总额 */
    private BigDecimal discountTotal;
    /** 使用该券的已支付 / 已完成订单数 */
    private Integer orderCount;

    /**
     * 展示状态：0 未开始 / 1 进行中 / 2 已结束 / 3 已停发。
     * 由服务端按当前时间与 status 计算，前端只读。
     */
    private Integer state;
}
