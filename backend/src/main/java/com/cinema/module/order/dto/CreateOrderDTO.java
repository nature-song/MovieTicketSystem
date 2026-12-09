package com.cinema.module.order.dto;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

import java.util.List;

@Data
public class CreateOrderDTO {

    @NotNull(message = "请选择场次")
    private Long scheduleId;

    /** 限购数量在 OrderService 中校验，以便返回业务错误码 3003 */
    @NotEmpty(message = "请选择座位")
    private List<Long> seatIds;

    /** 使用的优惠券（t_user_coupon.id），不传表示不使用 */
    private Long userCouponId;
}
