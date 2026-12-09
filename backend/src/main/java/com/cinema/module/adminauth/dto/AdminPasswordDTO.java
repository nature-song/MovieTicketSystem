package com.cinema.module.adminauth.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class AdminPasswordDTO {

    @NotBlank(message = "请输入新密码")
    @Size(min = 6, max = 20, message = "密码长度为 6 到 20 位")
    private String password;
}
