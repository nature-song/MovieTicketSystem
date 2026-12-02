package com.cinema.module.order.dto;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Data;

import java.util.List;

@Data
public class CreateOrderDTO {

    @NotNull(message = "请选择场次")
    private Long scheduleId;

    @NotEmpty(message = "请选择座位")
    @Size(max = 6, message = "单笔订单最多购买 6 张票")
    private List<Long> seatIds;
}
