package com.cinema.module.cinema.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.Data;

import java.time.LocalTime;

@Data
public class CinemaSaveDTO {

    @NotBlank(message = "请输入影院名称")
    @Size(max = 60, message = "影院名称不能超过 60 个字")
    private String name;

    @NotBlank(message = "请输入所在城市")
    private String city;

    @NotBlank(message = "请输入详细地址")
    private String address;

    private String phone;
    private LocalTime openTime;
    private LocalTime closeTime;

    @Size(max = 500, message = "影院简介不能超过 500 个字")
    private String intro;
}
