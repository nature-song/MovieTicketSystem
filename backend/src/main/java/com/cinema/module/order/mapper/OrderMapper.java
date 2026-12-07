package com.cinema.module.order.mapper;

import com.cinema.module.order.entity.Order;
import com.cinema.module.order.vo.OrderListItemVO;
import com.cinema.module.order.vo.OrderSeatVO;
import com.cinema.module.order.vo.OrderStatusCountVO;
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

    /** 我的订单分页，status 为空表示全部 */
    List<OrderListItemVO> selectPage(@Param("userId") Long userId,
                                     @Param("status") Integer status,
                                     @Param("offset") int offset,
                                     @Param("size") int size);

    long countByQuery(@Param("userId") Long userId, @Param("status") Integer status);

    /** 各状态订单数量 */
    List<OrderStatusCountVO> countGroupByStatus(@Param("userId") Long userId);

    /** 待支付订单置为已支付，附带支付方式与支付时间 */
    int updateToPaid(@Param("id") Long id, @Param("payType") Integer payType);
}
