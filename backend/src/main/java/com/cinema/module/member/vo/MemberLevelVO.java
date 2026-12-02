package com.cinema.module.member.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 会员等级，对应 t_member_level。
 */
@Data
public class MemberLevelVO {
    private Long id;
    private Integer levelNo;
    private String levelName;
    /** 升级所需累计消费 */
    private BigDecimal minConsume;
    private BigDecimal discountRate;
    private BigDecimal pointRate;
}
