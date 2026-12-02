package com.cinema.module.movie.dto;

import lombok.Data;

/**
 * 影片列表查询参数。
 * state 取值：showing 正在热映 / upcoming 即将上映 / all 全部
 */
@Data
public class MovieQueryDTO {
    private String keyword;
    private String state = "all";
    private Integer page = 1;
    private Integer size = 12;
}
