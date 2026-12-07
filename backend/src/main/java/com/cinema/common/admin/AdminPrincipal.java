package com.cinema.common.admin;

import lombok.AllArgsConstructor;
import lombok.Data;

/**
 * 当前登录管理员。cinemaId 为空表示超级管理员，可查看全部影院。
 */
@Data
@AllArgsConstructor
public class AdminPrincipal {
    private Long adminId;
    /** 影院长 ID；超级管理员为 null */
    private Long cinemaId;
    /** 1 影院管理员 / 2 超级管理员 */
    private Integer adminRole;

    public boolean isSuperAdmin() {
        return adminRole != null && adminRole == 2;
    }
}
