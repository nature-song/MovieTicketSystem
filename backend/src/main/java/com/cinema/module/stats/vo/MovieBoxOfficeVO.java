package com.cinema.module.stats.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 影片票房排行。
 */
@Data
public class MovieBoxOfficeVO {
    private Long movieId;
    private String movieTitle;
    private Long orderCount;
    private Long ticketCount;
    private BigDecimal boxOffice;
}
