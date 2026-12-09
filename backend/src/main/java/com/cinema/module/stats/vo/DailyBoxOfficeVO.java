package com.cinema.module.stats.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;

/**
 * 每日票房，用于趋势折线图。
 */
@Data
public class DailyBoxOfficeVO {
    private LocalDate showDate;
    private Long orderCount;
    private Long ticketCount;
    private BigDecimal boxOffice;
}
