package com.cinema.module.order.vo;

import lombok.Data;

/**
 * 各状态订单数量，用于「我的订单」标签页角标。
 */
@Data
public class OrderStatusCountVO {
    private Integer status;
    private Integer total;
}
