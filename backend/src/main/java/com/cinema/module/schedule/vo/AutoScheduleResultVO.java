package com.cinema.module.schedule.vo;

import lombok.AllArgsConstructor;
import lombok.Data;

import java.util.List;

@Data
@AllArgsConstructor
public class AutoScheduleResultVO {
    /** 实际生成的场次数 */
    private Integer created;
    /** 因档期不符被跳过的日期数 */
    private Integer skippedDays;
    /** 生成失败（当天已无足够空档）的日期数 */
    private Integer failedDays;
    private List<String> failedDates;
    private String message;
}
