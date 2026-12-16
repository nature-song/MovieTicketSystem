package com.cinema.module.order.mapper;

import com.cinema.module.order.dto.AdminOrderQueryDTO;
import com.cinema.module.order.entity.Order;
import com.cinema.module.order.vo.AdminOrderVO;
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

    /** 锁定订单行（SELECT ... FOR UPDATE），支付时串行化同一订单的并发请求 */
    Long lockById(@Param("id") Long id, @Param("userId") Long userId);

    List<OrderSeatVO> selectSeats(@Param("orderId") Long orderId);

    /** 我的订单分页，status 为空表示全部 */
    List<OrderListItemVO> selectPage(@Param("userId") Long userId,
                                     @Param("status") Integer status,
                                     @Param("offset") int offset,
                                     @Param("size") int size);

    long countByQuery(@Param("userId") Long userId, @Param("status") Integer status);

    /** 各状态订单数量 */
    List<OrderStatusCountVO> countGroupByStatus(@Param("userId") Long userId);

    /** 待支付订单置为已支付，同时写入支付方式、支付时间与取票码 */
    int updateToPaid(@Param("id") Long id,
                     @Param("payType") Integer payType,
                     @Param("pickupCode") String pickupCode);

    /** 待支付订单置为已取消（触发器负责释放座位） */
    int updateToCancelled(@Param("id") Long id, @Param("userId") Long userId);

    /* ---------------- 管理端 ---------------- */

    List<AdminOrderVO> selectAdminPage(@Param("q") AdminOrderQueryDTO query,
                                       @Param("offset") int offset,
                                       @Param("size") int size);

    long countAdmin(@Param("q") AdminOrderQueryDTO query);

    AdminOrderVO selectAdminDetail(@Param("id") Long id);

    /** 管理员代客取消未支付订单 */
    int updateToCancelledByAdmin(@Param("id") Long id);

    /** 已支付置为已完成（取票码核销） */
    int updateToCompleted(@Param("id") Long id);

    /** 已支付置为退款中（用户提交退票申请后） */
    int updateToRefunding(@Param("id") Long id, @Param("userId") Long userId);
}
