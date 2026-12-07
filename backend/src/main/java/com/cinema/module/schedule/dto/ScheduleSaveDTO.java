package com.cinema.module.schedule.dto;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import lombok.Data;
import org.springframework.format.annotation.DateTimeFormat;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalTime;

/**
 * 单条添加场次。
 */
@Data
public class ScheduleSaveDTO {

    private Long cinemaId;

    @NotNull(message = "请选择影厅")
    private Long hallId;

    @NotNull(message = "请选择影片")
    private Long movieId;

    @NotNull(message = "请选择放映日期")
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate showDate;

    @NotNull(message = "请选择开场时间")
    @DateTimeFormat(iso = DateTimeFormat.ISO.TIME)
    private LocalTime startTime;

    @NotNull(message = "请选择制式")
    @Min(value = 1, message = "制式不正确")
    @Max(value = 4, message = "制式不正确")
    private Integer showType;

    @NotNull(message = "请选择语言版本")
    @Min(value = 1, message = "语言版本不正确")
    @Max(value = 2, message = "语言版本不正确")
    private Integer langType;

    @NotNull(message = "请输入票价")
    @DecimalMin(value = "0.01", message = "票价必须大于 0")
    private BigDecimal basePrice;
}
