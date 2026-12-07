package com.cinema.module.payment.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
public class PayDTO {

    @NotNull(message = "请指定订单")
    private Long orderId;

    /** 1 模拟 / 2 支付宝 / 3 微信 */
    @NotNull(message = "请选择支付方式")
    @Min(value = 1, message = "支付方式不正确")
    @Max(value = 3, message = "支付方式不正确")
    private Integer channel;
}
