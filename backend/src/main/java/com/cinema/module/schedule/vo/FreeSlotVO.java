package com.cinema.module.schedule.vo;

import lombok.Data;

import java.time.LocalDate;
import java.time.LocalTime;
import java.util.List;

/**
 * 某影厅某天的占用与空闲情况。
 */
@Data
public class FreeSlotVO {
    private Long hallId;
    private String hallName;
    private Long cinemaId;
    private String cinemaName;
    private LocalDate showDate;
    private LocalTime openTime;
    private LocalTime closeTime;
    /** 已排场次的时间区间 */
    private List<TimeRangeVO> occupied;
    /** 可用于排片的空闲区间（已扣除前后 15 分钟清场间隔） */
    private List<TimeRangeVO> free;
}
