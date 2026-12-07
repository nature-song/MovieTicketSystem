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
 * 批量排片参数，对应存储过程 sp_generate_schedules 的入参。
 */
@Data
public class ScheduleBatchDTO {

    private Long cinemaId;

    @NotNull(message = "请选择影厅")
    private Long hallId;

    @NotNull(message = "请选择影片")
    private Long movieId;

    @NotNull(message = "请选择起始日期")
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate startDate;

    @NotNull(message = "请选择结束日期")
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate endDate;

    @NotNull(message = "请选择首场时间")
    @DateTimeFormat(iso = DateTimeFormat.ISO.TIME)
    private LocalTime firstStart;

    @NotNull(message = "请输入每天场次")
    @Min(value = 1, message = "每天至少 1 场")
    @Max(value = 20, message = "每天最多 20 场")
    private Integer perDay;

    @NotNull(message = "请输入场间间隔")
    @Min(value = 0, message = "间隔不能为负")
    @Max(value = 120, message = "间隔不能超过 120 分钟")
    private Integer intervalMin;

    @NotNull(message = "请输入票价")
    @DecimalMin(value = "0.01", message = "票价必须大于 0")
    private BigDecimal basePrice;

    @NotNull(message = "请选择制式")
    @Min(value = 1, message = "制式不正确")
    @Max(value = 4, message = "制式不正确")
    private Integer showType;

    @NotNull(message = "请选择语言版本")
    @Min(value = 1, message = "语言版本不正确")
    @Max(value = 2, message = "语言版本不正确")
    private Integer langType;
}
