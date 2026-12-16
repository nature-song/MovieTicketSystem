package com.cinema.module.coupon.dto;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 管理端新建 / 编辑优惠券模板。
 *
 * 三种券的字段约定：
 * - 满减（1）：faceValue 必填且大于 0，minAmount 必填且大于 0，且 faceValue 不大于 minAmount
 * - 折扣（2）：discountRate 必填（0.01~0.99，如 0.90 表示 9 折），minAmount 可为 0
 * - 立减（3）：faceValue 必填且大于 0，minAmount 固定为 0
 */
@Data
public class CouponSaveDTO {

    @NotBlank(message = "请输入优惠券名称")
    @Size(max = 50, message = "名称不能超过 50 个字")
    private String name;

    @NotNull(message = "请选择券类型")
    @Min(value = 1, message = "券类型不正确")
    @Max(value = 3, message = "券类型不正确")
    private Integer couponType;

    @DecimalMin(value = "0", message = "面额不能为负")
    private BigDecimal faceValue;

    @DecimalMin(value = "0.01", message = "折扣率不正确")
    @DecimalMax(value = "0.99", message = "折扣率不正确")
    private BigDecimal discountRate;

    @DecimalMin(value = "0", message = "使用门槛不能为负")
    private BigDecimal minAmount;

    @NotNull(message = "请选择有效期开始时间")
    private LocalDateTime validStart;

    @NotNull(message = "请选择有效期结束时间")
    private LocalDateTime validEnd;

    @NotNull(message = "请输入发行总量")
    @Min(value = 1, message = "发行总量至少为 1")
    @Max(value = 1000000, message = "发行总量不能超过 100 万")
    private Integer totalQty;

    /** 0 全场通用 / 1 指定影片 */
    @Min(value = 0, message = "适用范围不正确")
    @Max(value = 1, message = "适用范围不正确")
    private Integer scopeType = 0;

    /** 指定影片 ID，scopeType = 1 时必填 */
    private Long movieId;

    /** 仅新建时生效：1 立即上架（默认）/ 0 暂不上架 */
    @Min(value = 0, message = "上架状态不正确")
    @Max(value = 1, message = "上架状态不正确")
    private Integer status = 1;
}
