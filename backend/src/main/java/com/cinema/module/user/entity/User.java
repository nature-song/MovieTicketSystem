package com.cinema.module.user.entity;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 对应 t_user
 */
@Data
public class User {
    private Long id;
    private String userNo;
    private String phone;
    private String password;
    private String nickname;
    private String avatar;
    private Integer gender;
    private LocalDate birthday;
    private String email;
    private Long memberLevelId;
    private Integer points;
    private BigDecimal totalConsume;
    private Integer status;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
