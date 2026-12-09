package com.cinema.module.schedule.dto;

import lombok.Data;
import org.springframework.format.annotation.DateTimeFormat;

import java.time.LocalDate;

/**
 * 场次查询条件，对应设计报告 B-04「影院 / 影片 / 日期筛选」。
 * 三个条件均可选，允许只按影院或只按日期浏览。
 */
@Data
public class ScheduleQueryDTO {

    /** 影片 ID，可选 */
    private Long movieId;

    /** 影院 ID，可选 */
    private Long cinemaId;

    /** 城市，可选（该城市下所有影院） */
    private String city;

    /** 放映日期，不传则默认今天 */
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate date;
}
