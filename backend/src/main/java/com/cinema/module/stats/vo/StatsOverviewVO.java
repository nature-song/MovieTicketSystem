package com.cinema.module.stats.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 管理端首页概览数据。
 */
@Data
public class StatsOverviewVO {
    private BigDecimal todayBoxOffice;
    private Long todayOrders;
    private Long todayTickets;
    private BigDecimal monthBoxOffice;
}
