package com.cinema.module.cinema.vo;

import lombok.Data;

@Data
public class HallVO {
    private Long id;
    private Long cinemaId;
    private String cinemaName;
    private String hallNo;
    private String name;
    private Integer hallType;
    private Integer rowCount;
    private Integer colCount;
    private Integer seatCount;
    private Integer status;
}
