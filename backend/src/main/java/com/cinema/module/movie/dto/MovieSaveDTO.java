package com.cinema.module.movie.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Data;
import org.springframework.format.annotation.DateTimeFormat;

import java.time.LocalDate;

@Data
public class MovieSaveDTO {

    @NotBlank(message = "请输入片名")
    @Size(max = 100, message = "片名不能超过 100 个字")
    private String title;

    private String genre;
    private String director;
    private String actors;
    private String country;
    private String language;

    @NotNull(message = "请输入片长")
    @Min(value = 1, message = "片长至少 1 分钟")
    @Max(value = 600, message = "片长不能超过 600 分钟")
    private Integer duration;

    @NotNull(message = "请选择上映日期")
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate releaseDate;

    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate offlineDate;

    @Size(max = 2000, message = "简介不能超过 2000 个字")
    private String intro;
}
