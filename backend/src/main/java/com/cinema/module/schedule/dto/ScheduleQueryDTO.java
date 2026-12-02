package com.cinema.module.schedule.dto;

import lombok.Data;
import org.springframework.format.annotation.DateTimeFormat;

import java.time.LocalDate;

@Data
public class ScheduleQueryDTO {

    /** 影片 ID，必填 */
    private Long movieId;

    /** 放映日期，不传则默认今天 */
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate date;
}
