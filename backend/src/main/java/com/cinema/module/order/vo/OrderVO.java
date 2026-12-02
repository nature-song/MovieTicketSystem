package com.cinema.module.order.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

/**
 * 订单详情，返回给前端。
 */
@Data
public class OrderVO {
    private Long id;
    private String orderNo;

    /** 0 待支付 / 1 已支付 / 2 已完成 / 3 已取消 / 4 退款中 / 5 已退款 */
    private Integer status;
    private Integer ticketCount;

    private BigDecimal totalAmount;
    private BigDecimal discountAmount;
    private BigDecimal couponAmount;
    private BigDecimal pointsAmount;
    private BigDecimal payAmount;

    private String pickupCode;
    private LocalDateTime expireTime;
    private LocalDateTime payTime;
    private LocalDateTime createdAt;

    private Long scheduleId;
    private String movieTitle;
    private String cinemaName;
    private String hallName;
    private LocalDate showDate;
    private LocalDateTime startTime;
    private LocalDateTime endTime;

    private List<OrderSeatVO> seats;
}
