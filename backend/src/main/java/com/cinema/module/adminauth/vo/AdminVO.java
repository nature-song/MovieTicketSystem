package com.cinema.module.adminauth.vo;

import lombok.Data;

@Data
public class AdminVO {
    private Long id;
    private String username;
    private String realName;
    private Long cinemaId;
    private String cinemaName;
    /** 1 影院管理员 / 2 超级管理员 */
    private Integer role;
}
