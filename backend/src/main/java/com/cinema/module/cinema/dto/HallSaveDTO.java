package com.cinema.module.cinema.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Data;

import java.util.List;

@Data
public class HallSaveDTO {

    /** 超级管理员创建时必须指定；影院管理员忽略此值 */
    private Long cinemaId;

    @NotBlank(message = "请输入影厅名称")
    @Size(max = 30, message = "影厅名称不能超过 30 个字")
    private String name;

    /** 1 普通 / 2 IMAX / 3 3D / 4 情侣 */
    @NotNull(message = "请选择影厅类型")
    @Min(value = 1, message = "影厅类型不正确")
    @Max(value = 4, message = "影厅类型不正确")
    private Integer hallType;

    @NotNull(message = "请输入座位行数")
    @Min(value = 1, message = "行数至少为 1")
    @Max(value = 99, message = "行数不能超过 99")
    private Integer rowCount;

    @NotNull(message = "请输入座位列数")
    @Min(value = 1, message = "列数至少为 1")
    @Max(value = 99, message = "列数不能超过 99")
    private Integer colCount;

    /** 情侣座所在行号，可空 */
    private List<Integer> coupleRows;

    /** 无障碍座所在行号，可空 */
    private List<Integer> accessibleRows;
}
