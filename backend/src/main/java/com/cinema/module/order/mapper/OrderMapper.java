package com.cinema.module.order.mapper;

import com.cinema.module.order.entity.Order;
import com.cinema.module.order.vo.OrderSeatVO;
import com.cinema.module.order.vo.OrderVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.math.BigDecimal;
import java.util.List;

@Mapper
public interface OrderMapper {

    int insert(Order order);

    int insertItem(@Param("orderId") Long orderId,
                   @Param("scheduleId") Long scheduleId,
                   @Param("seatId") Long seatId,
                   @Param("price") BigDecimal price,
                   @Param("discountShare") BigDecimal discountShare);

    OrderVO selectDetail(@Param("id") Long id, @Param("userId") Long userId);

    List<OrderSeatVO> selectSeats(@Param("orderId") Long orderId);
}
