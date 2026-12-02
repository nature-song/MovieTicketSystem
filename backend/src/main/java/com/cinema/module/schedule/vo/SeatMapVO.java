package com.cinema.module.schedule.vo;

import lombok.Data;

import java.util.List;

/**
 * 选座页数据：场次信息 + 影厅尺寸 + 所有座位。
 */
@Data
public class SeatMapVO {
    private ScheduleVO schedule;
    private List<SeatVO> seats;
}
