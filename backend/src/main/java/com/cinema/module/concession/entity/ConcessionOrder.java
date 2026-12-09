package com.cinema.module.concession.entity;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class ConcessionOrder {
    private Long id;
    private String orderNo;
    private Long userId;
    private Long cinemaId;
    private BigDecimal totalAmount;
    private String pickupCode;
    /** 0 待支付 1 已支付 2 已取货 3 已取消 */
    private Integer status;
    private LocalDateTime payTime;
    private LocalDateTime createdAt;
}
