package com.cinema.module.order.entity;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 对应 t_order
 */
@Data
public class Order {
    private Long id;
    private String orderNo;
    private Long userId;
    private Long scheduleId;
    private Integer ticketCount;
    private BigDecimal totalAmount;
    private BigDecimal discountAmount;
    private BigDecimal couponAmount;
    private BigDecimal pointsAmount;
    private BigDecimal payAmount;
    private Long userCouponId;
    private Integer pointsUsed;
    private Integer payType;
    private Integer status;
    private String pickupCode;
    private LocalDateTime expireTime;
    private LocalDateTime payTime;
}
