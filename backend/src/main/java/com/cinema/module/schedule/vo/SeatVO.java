package com.cinema.module.schedule.vo;

import lombok.Data;

/**
 * 座位状态：0 可售 / 1 已售 / 2 不可用。
 */
@Data
public class SeatVO {
    private Long id;
    private Integer rowNo;
    private Integer colNo;
    /** 0 普通 / 1 情侣 / 2 无障碍 */
    private Integer seatType;
    private Integer status;
}
