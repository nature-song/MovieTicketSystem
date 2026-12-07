package com.cinema.module.cinema.entity;

import lombok.Data;

@Data
public class Hall {
    private Long id;
    private Long cinemaId;
    private String hallNo;
    private String name;
    private Integer hallType;
    private Integer rowCount;
    private Integer colCount;
    private Integer seatCount;
    private Integer status;
}
