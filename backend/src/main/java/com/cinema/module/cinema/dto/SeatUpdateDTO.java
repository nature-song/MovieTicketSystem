package com.cinema.module.cinema.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 调整单个座位的类型或启用状态（接口 D-12）。
 */
@Data
public class SeatUpdateDTO {

    /** 0 普通 / 1 情侣 / 2 无障碍 */
    @NotNull(message = "请选择座位类型")
    @Min(value = 0, message = "座位类型不正确")
    @Max(value = 2, message = "座位类型不正确")
    private Integer seatType;

    /** 1 可售 / 0 停用 */
    @NotNull(message = "请选择座位状态")
    @Min(value = 0, message = "座位状态不正确")
    @Max(value = 1, message = "座位状态不正确")
    private Integer status;
}
