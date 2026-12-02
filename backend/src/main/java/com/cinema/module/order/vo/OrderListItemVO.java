package com.cinema.module.order.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 我的订单列表项，不含座位明细。
 */
@Data
public class OrderListItemVO {
    private Long id;
    private String orderNo;
    private Integer status;
    private Integer ticketCount;
    private BigDecimal payAmount;
    private String pickupCode;
    private LocalDateTime expireTime;
    private LocalDateTime createdAt;

    private String movieTitle;
    private String poster;
    private String cinemaName;
    private String hallName;
    private LocalDate showDate;
    private LocalDateTime startTime;
}
