package com.cinema.module.user.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class AdminUserVO {
    private Long id;
    private String userNo;
    private String phone;
    private String nickname;
    private String levelName;
    private Integer points;
    private BigDecimal totalConsume;
    /** 1 正常 / 0 冻结 */
    private Integer status;
    private LocalDateTime createdAt;
}
