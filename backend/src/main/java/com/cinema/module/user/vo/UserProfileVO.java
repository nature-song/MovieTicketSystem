package com.cinema.module.user.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 个人资料，比 UserVO 多出性别、生日、邮箱与注册时间。
 */
@Data
public class UserProfileVO {
    private Long id;
    private String userNo;
    private String phone;
    private String nickname;
    private String avatar;
    /** 0 未知 / 1 男 / 2 女 */
    private Integer gender;
    private LocalDate birthday;
    private String email;
    private String levelName;
    private BigDecimal discountRate;
    private Integer points;
    private BigDecimal totalConsume;
    private LocalDateTime createdAt;
}
