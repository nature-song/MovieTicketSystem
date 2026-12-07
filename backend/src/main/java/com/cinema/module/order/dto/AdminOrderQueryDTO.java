package com.cinema.module.order.dto;

import lombok.Data;
import org.springframework.format.annotation.DateTimeFormat;

import java.time.LocalDate;

@Data
public class AdminOrderQueryDTO {

    /** 订单号模糊匹配 */
    private String orderNo;
    /** 下单用户手机号 */
    private String phone;
    /** 影院，超级管理员可传，影院管理员强制为本店 */
    private Long cinemaId;
    private Integer status;
    /** 下单日期区间 */
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate startDate;
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate endDate;

    private Integer page = 1;
    private Integer size = 10;
}
