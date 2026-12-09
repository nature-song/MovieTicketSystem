package com.cinema.module.coupon.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 可领取的优惠券模板，用于领券中心。
 */
@Data
public class CouponTemplateVO {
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
    /** 0 全场通用 / 1 指定影片 */
    private Integer scopeType;
    private Long movieId;
    private String movieTitle;
    private Integer remainQty;
    /** 当前用户是否已领取 */
    private Boolean claimed;
}
