package com.cinema.module.concession.vo;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class ProductVO {
    private Long id;
    private String productNo;
    private Long cinemaId;
    private String cinemaName;
    private String category;
    private String name;
    private BigDecimal price;
    private Integer stock;
    private String image;
    private Integer status;
}
