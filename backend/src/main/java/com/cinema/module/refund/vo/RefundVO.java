package com.cinema.module.refund.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

@Data
public class RefundVO {
    private Long id;
    private String refundNo;
    private Long orderId;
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

    private BigDecimal refundAmount;
    private String reason;
    /** 0 待审核 / 1 通过 / 2 驳回 */
    private Integer status;
    private String auditAdminName;
    private String auditRemark;
    private LocalDateTime auditTime;
    private LocalDateTime createdAt;
}
