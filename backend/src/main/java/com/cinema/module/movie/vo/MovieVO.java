package com.cinema.module.movie.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;

/**
 * 影片展示信息。列表与详情共用，列表只取其中部分字段。
 */
@Data
public class MovieVO {
    private Long id;
    private String movieNo;
    private String title;
    private String genre;
    private String director;
    private String actors;
    private String country;
    private String language;
    private Integer duration;
    private LocalDate releaseDate;
    private LocalDate offlineDate;
    private String intro;
    private String poster;
    private BigDecimal avgScore;
    private Integer commentCount;
    /** 1 上架 / 0 下架，仅管理端使用 */
    private Integer status;
}
