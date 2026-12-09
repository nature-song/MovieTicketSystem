package com.cinema.module.cinema.vo;

import lombok.Data;

/**
 * 管理端座位信息，用于座位布局编辑。
 */
@Data
public class AdminSeatVO {
    private Long id;
    private Long hallId;
    private Integer rowNo;
    private Integer colNo;
    /** 0 普通 / 1 情侣 / 2 无障碍 */
    private Integer seatType;
    /** 1 可售 / 0 停用 */
    private Integer status;
}
