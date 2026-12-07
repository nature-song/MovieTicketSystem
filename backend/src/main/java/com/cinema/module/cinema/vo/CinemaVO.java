package com.cinema.module.cinema.vo;

import lombok.Data;

import java.time.LocalTime;

@Data
public class CinemaVO {
    private Long id;
    private String cinemaNo;
    private String name;
    private String city;
    private String address;
    private String phone;
    private LocalTime openTime;
    private LocalTime closeTime;
    private String intro;
    private Integer status;
    private Integer hallCount;
}
