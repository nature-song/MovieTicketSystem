package com.cinema.module.adminauth.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class AdminSaveDTO {

    @NotBlank(message = "请输入登录账号")
    @Size(max = 30, message = "账号不能超过 30 个字符")
    private String username;

    @NotBlank(message = "请输入初始密码")
    @Size(min = 6, max = 20, message = "密码长度为 6 到 20 位")
    private String password;

    @NotBlank(message = "请输入姓名")
    @Size(max = 30, message = "姓名不能超过 30 个字")
    private String realName;

    /** 1 影院管理员 / 2 超级管理员 */
    @NotNull(message = "请选择角色")
    @Min(value = 1, message = "角色不正确")
    @Max(value = 2, message = "角色不正确")
    private Integer role;

    /** 角色为影院管理员时必填 */
    private Long cinemaId;
}
