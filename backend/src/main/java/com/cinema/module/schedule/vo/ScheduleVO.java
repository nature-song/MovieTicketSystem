package com.cinema.module.schedule.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 场次展示信息。列表与详情共用。
 */
@Data
public class ScheduleVO {
    private Long id;
    private String scheduleNo;

    private Long cinemaId;
    private String cinemaName;
    private String city;
    private String address;

    private Long hallId;
    private String hallName;
    private Integer hallType;
    private Integer rowCount;
    private Integer colCount;

    private Long movieId;
    private String movieTitle;

    private LocalDate showDate;
    private LocalDateTime startTime;
    private LocalDateTime endTime;

    /** 1 2D / 2 3D / 3 IMAX / 4 特色厅 */
    private Integer showType;
    /** 1 原版 / 2 国语 */
    private Integer langType;
    private BigDecimal basePrice;

    private Integer seatTotal;
    private Integer seatSold;
    /** 剩余可售座位，由 service 计算 */
    private Integer availableSeats;

    /** 1 售票 / 0 停售 / 2 已结束，仅管理端使用 */
    private Integer status;
}
