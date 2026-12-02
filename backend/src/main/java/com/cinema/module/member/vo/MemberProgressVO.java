package com.cinema.module.member.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 会员成长进度：当前等级、下一级门槛、完成比例。
 */
@Data
public class MemberProgressVO {
    private MemberLevelVO currentLevel;
    /** 已是最高等级时为 null */
    private MemberLevelVO nextLevel;
    private BigDecimal totalConsume;
    /** 当前等级门槛 */
    private BigDecimal currentThreshold;
    /** 下一等级门槛，已满级为 null */
    private BigDecimal nextThreshold;
    /** 0 ~ 1，已满级为 1 */
    private double progress;
    /** 距下一级还差多少元，已满级为 0 */
    private BigDecimal remainingAmount;
}
