package com.cinema.module.coupon.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 用户持有的优惠券。
 */
@Data
public class UserCouponVO {
    /** t_user_coupon 主键 */
    private Long id;
    private Long couponId;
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
    /** 0 未使用 / 1 已使用 / 2 已过期 */
    private Integer status;
    private LocalDateTime receiveTime;
    private LocalDateTime useTime;
}
