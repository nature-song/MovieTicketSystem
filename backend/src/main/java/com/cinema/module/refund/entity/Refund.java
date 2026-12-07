package com.cinema.module.refund.entity;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class Refund {
    private Long id;
    private String refundNo;
    private Long orderId;
    private String reason;
    private BigDecimal refundAmount;
    /** 0 待审核 / 1 通过 / 2 驳回 */
    private Integer status;
    private Long auditAdminId;
    private LocalDateTime auditTime;
    private String auditRemark;
}
