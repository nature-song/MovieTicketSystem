package com.cinema.module.movie.entity;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;

@Data
public class Movie {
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
    private Integer status;
}
