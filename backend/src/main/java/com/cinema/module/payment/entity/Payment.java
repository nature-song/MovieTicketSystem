package com.cinema.module.payment.entity;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 对应 t_payment（支付流水）
 */
@Data
public class Payment {
    private Long id;
    private String payNo;
    private Long orderId;
    /** 1 模拟 / 2 支付宝 / 3 微信 */
    private Integer channel;
    private BigDecimal amount;
    /** 0 待支付 / 1 成功 / 2 失败 */
    private Integer status;
    private String tradeNo;
    private LocalDateTime payTime;
}
