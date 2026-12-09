package com.cinema.module.stats.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 单场上座率，取自数据库视图 v_schedule_attendance。
 */
@Data
public class AttendanceVO {
    private Long scheduleId;
    private String scheduleNo;
    private String cinemaName;
    private String hallName;
    private String movieTitle;
    private LocalDate showDate;
    private LocalDateTime startTime;
    private Integer seatTotal;
    private Integer seatSold;
    /** 上座率百分比，例如 12.34 表示 12.34% */
    private BigDecimal attendanceRate;
}
