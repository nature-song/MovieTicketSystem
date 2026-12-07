package com.cinema.module.cinema.entity;

import lombok.Data;

import java.time.LocalTime;

@Data
public class Cinema {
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
}
