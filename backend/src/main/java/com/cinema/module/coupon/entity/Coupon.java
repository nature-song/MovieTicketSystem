package com.cinema.module.coupon.entity;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 优惠券模板，对应 t_coupon。
 *
 * 字段口径：
 * - couponType：1 满减 / 2 折扣 / 3 立减
 * - 满减、立减用 faceValue；折扣用 discountRate（0.90 表示 9 折）
 * - minAmount 为使用门槛，0 表示无门槛
 * - remainQty 为剩余可领数量，与已领取数量之和等于 totalQty
 */
@Data
public class Coupon {
    private Long id;
    private String couponNo;
    private String name;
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
    /** 1 有效 / 0 停发 */
    private Integer status;
    private LocalDateTime createdAt;
}
