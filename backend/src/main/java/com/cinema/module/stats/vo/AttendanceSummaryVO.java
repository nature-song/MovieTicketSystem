package com.cinema.module.stats.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.util.List;

/**
 * 上座率统计：区间汇总 + 上座率最高的场次。
 */
@Data
public class AttendanceSummaryVO {
    /** 区间内场次总数 */
    private Long sessionCount;
    /** 区间平均上座率（百分比） */
    private BigDecimal avgRate;
    /** 上座率排行 */
    private List<AttendanceVO> items;
}
