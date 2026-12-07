package com.cinema.module.adminauth.entity;

import lombok.Data;

import java.time.LocalDateTime;

/**
 * 对应 t_admin
 */
@Data
public class Admin {
    private Long id;
    private String username;
    private String password;
    private String realName;
    private Long cinemaId;
    /** 1 影院管理员 / 2 超级管理员 */
    private Integer role;
    private Integer status;
    private LocalDateTime lastLoginAt;
}
