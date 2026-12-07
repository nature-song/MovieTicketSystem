package com.cinema.module.order.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 管理端订单列表与详情。
 */
@Data
public class AdminOrderVO {
    private Long id;
    private String orderNo;

    private Long userId;
    private String userPhone;
    private String userNickname;

    private Long cinemaId;
    private String cinemaName;
    private String movieTitle;
    private String hallName;
    private LocalDate showDate;
    private LocalDateTime startTime;

    private Integer ticketCount;
    private BigDecimal totalAmount;
    private BigDecimal payAmount;
    private Integer status;
    private String pickupCode;
    private LocalDateTime payTime;
    private LocalDateTime expireTime;
    private LocalDateTime createdAt;
}
