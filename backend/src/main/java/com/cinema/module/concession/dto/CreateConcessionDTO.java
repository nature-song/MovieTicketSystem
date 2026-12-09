package com.cinema.module.concession.dto;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

import java.util.List;

@Data
public class CreateConcessionDTO {

    @NotNull(message = "请选择取货影院")
    private Long cinemaId;

    @NotEmpty(message = "请选择卖品")
    @Valid
    private List<Item> items;

    @Data
    public static class Item {
        @NotNull(message = "商品不存在")
        private Long productId;

        @NotNull(message = "请输入数量")
        @Min(value = 1, message = "数量至少为 1")
        @Max(value = 99, message = "单件商品最多 99 份")
        private Integer quantity;
    }
}
