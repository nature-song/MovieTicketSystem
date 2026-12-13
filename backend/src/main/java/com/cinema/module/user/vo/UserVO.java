package com.cinema.module.user.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 返回给前端的用户信息。不包含密码等敏感字段。
 */
@Data
public class UserVO {
    private Long id;
    private String userNo;
    private String phone;
    private String nickname;
    private String avatar;
    private Integer gender;
    private Long memberLevelId;
    private String levelName;
    private BigDecimal discountRate;
    private Integer points;
    private BigDecimal totalConsume;

    /** 1 正常 / 0 冻结 */
    private Integer status;
}
