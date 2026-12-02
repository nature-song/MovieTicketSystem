package com.cinema.module.order.vo;

import lombok.Data;

/**
 * 订单中的座位。
 */
@Data
public class OrderSeatVO {
    private Integer rowNo;
    private Integer colNo;
    private Integer seatType;
}
