package com.cinema.module.order.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.result.PageResult;
import com.cinema.module.coupon.service.CouponService;
import com.cinema.module.order.dto.CreateOrderDTO;
import com.cinema.module.order.entity.Order;
import com.cinema.module.order.mapper.OrderMapper;
import com.cinema.module.order.vo.OrderListItemVO;
import com.cinema.module.order.vo.OrderStatusCountVO;
import com.cinema.module.order.vo.OrderVO;
import com.cinema.module.schedule.service.ScheduleService;
import com.cinema.module.schedule.vo.ScheduleVO;
import com.cinema.module.schedule.vo.SeatVO;
import com.cinema.module.user.service.UserService;
import com.cinema.module.user.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;

/**
 * 下单与订单查询。
 *
 * 座位冲突由 uk_schedule_seat(schedule_id, seat_id, hold_flag) 唯一索引兜底：
 * 两个人同时抢同一座位时，后插入的一方会触发重复键，整笔订单回滚。
 */
@Service
@RequiredArgsConstructor
public class OrderService {

    /** 未支付订单锁座时长（分钟），对应规则 R-02 */
    private static final int LOCK_MINUTES = 15;
    /** 单笔限购数量，对应规则 R-05 */
    private static final int MAX_TICKETS = 6;

    private static final SecureRandom RANDOM = new SecureRandom();
    private static final DateTimeFormatter ORDER_NO_TIME =
            DateTimeFormatter.ofPattern("yyyyMMddHHmmss");

    private final OrderMapper orderMapper;
    private final ScheduleService scheduleService;
    private final CouponService couponService;
    private final UserService userService;

    @Transactional(rollbackFor = Exception.class)
    public OrderVO create(Long userId, CreateOrderDTO dto) {
        userService.assertActive(userId);
        // 先锁场次行：同场次并发下单串行化，避免 FK 的 S 锁与触发器 X 锁升级死锁
        scheduleService.lockForOrder(dto.getScheduleId());
        ScheduleVO schedule = scheduleService.detail(dto.getScheduleId());
        if (schedule.getStartTime().isBefore(LocalDateTime.now())) {
            throw new BizException(ErrorCode.SCHEDULE_ENDED, "该场次已开场，无法购票");
        }

        List<Long> seatIds = dto.getSeatIds().stream().distinct().toList();
        if (seatIds.size() > MAX_TICKETS) {
            throw new BizException(ErrorCode.PURCHASE_LIMIT_EXCEEDED, "单笔订单最多购买 6 张票");
        }

        List<SeatVO> seats = scheduleService.seatsByIds(schedule.getId(), seatIds);
        if (seats.size() != seatIds.size()) {
            throw new BizException(ErrorCode.SEAT_NOT_FOUND, "所选座位不存在");
        }
        for (SeatVO seat : seats) {
            if (seat.getState() == null) {
                continue;
            }
            if (seat.getState() == 3) {
                throw new BizException(ErrorCode.SEAT_NOT_AVAILABLE, "所选座位不可售");
            }
            if (seat.getState() != 0) {
                throw new BizException(ErrorCode.SEAT_OCCUPIED, "座位已被占用，请重新选择");
            }
        }

        UserVO user = userService.getById(userId);
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED, "用户不存在");
        }

        BigDecimal unitPrice = schedule.getBasePrice();
        BigDecimal count = BigDecimal.valueOf(seats.size());
        BigDecimal total = unitPrice.multiply(count).setScale(2, RoundingMode.HALF_UP);

        BigDecimal rate = user.getDiscountRate() == null ? BigDecimal.ONE : user.getDiscountRate();
        // 会员折扣后的应付金额，优惠券以此为基数计算抵扣（规则 R-06）
        BigDecimal afterMemberDiscount = total.multiply(rate).setScale(2, RoundingMode.HALF_UP);
        BigDecimal discount = total.subtract(afterMemberDiscount);
        BigDecimal discountPerSeat = unitPrice
                .multiply(BigDecimal.ONE.subtract(rate))
                .setScale(2, RoundingMode.HALF_UP);

        BigDecimal couponAmount = BigDecimal.ZERO;
        if (dto.getUserCouponId() != null) {
            couponAmount = couponService.calculate(
                    userId, dto.getUserCouponId(), schedule, afterMemberDiscount);
        }
        BigDecimal payAmount = afterMemberDiscount.subtract(couponAmount).max(BigDecimal.ZERO);

        Order order = new Order();
        order.setUserId(userId);
        order.setScheduleId(schedule.getId());
        order.setTicketCount(seats.size());
        order.setTotalAmount(total);
        order.setDiscountAmount(discount);
        order.setCouponAmount(couponAmount);
        order.setPointsAmount(BigDecimal.ZERO);
        order.setPayAmount(payAmount);
        order.setStatus(0);
        // 取票码在支付成功时生成，下单阶段为空
        order.setPickupCode(null);
        order.setExpireTime(LocalDateTime.now().plusMinutes(LOCK_MINUTES));

        insertOrderWithNoRetry(order);

        for (SeatVO seat : seats) {
            try {
                orderMapper.insertItem(order.getId(), schedule.getId(), seat.getId(),
                        unitPrice, discountPerSeat);
            } catch (DuplicateKeyException e) {
                throw new BizException(ErrorCode.SEAT_OCCUPIED, "座位已被他人抢占，请重新选择");
            }
        }

        if (dto.getUserCouponId() != null) {
            couponService.markUsed(dto.getUserCouponId(), order.getId());
        }

        return detail(userId, order.getId());
    }

    /**
     * 支付前锁定订单行，同一订单的并发支付请求在此排队：
     * 第一个事务提交后，其余事务读到已支付状态并返回 3005，不会重复写支付流水。
     */
    public void lockForPay(Long orderId, Long userId) {
        orderMapper.lockById(orderId, userId);
    }

    public OrderVO detail(Long userId, Long orderId) {
        OrderVO vo = orderMapper.selectDetail(orderId, userId);
        if (vo == null) {
            throw new BizException(ErrorCode.ORDER_NOT_FOUND, "订单不存在");
        }
        vo.setSeats(orderMapper.selectSeats(orderId));
        return vo;
    }

    /** 我的订单分页，status 为 null 表示全部 */
    public PageResult<OrderListItemVO> page(Long userId, Integer status, Integer page, Integer size) {
        int p = page == null || page < 1 ? 1 : page;
        int s = size == null || size < 1 ? 10 : Math.min(size, 50);

        long total = orderMapper.countByQuery(userId, status);
        if (total == 0) {
            return PageResult.of(0, p, s, List.of());
        }
        List<OrderListItemVO> records = orderMapper.selectPage(userId, status, (p - 1) * s, s);
        return PageResult.of(total, p, s, records);
    }

    /** 各状态订单数量，用于标签页角标 */
    public List<OrderStatusCountVO> statusCounts(Long userId) {
        return orderMapper.countGroupByStatus(userId);
    }

    /**
     * 取消未支付订单。座位由 t_order 更新触发器释放（规则 R-02、状态机 0→3）。
     */
    @Transactional(rollbackFor = Exception.class)
    public OrderVO cancel(Long userId, Long orderId) {
        OrderVO order = detail(userId, orderId);
        if (order.getStatus() != 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "只有待支付订单可以取消");
        }
        int rows = orderMapper.updateToCancelled(orderId, userId);
        if (rows == 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单状态已变更，请刷新后重试");
        }
        couponService.releaseByOrderId(orderId);
        return detail(userId, orderId);
    }

    /**
     * 把待支付订单标记为已支付，写入支付方式与取票码。
     * 积分累计、累计消费与会员升级由数据库触发器完成。
     */
    public void markPaid(Long orderId, Integer payType, String pickupCode) {
        int rows = orderMapper.updateToPaid(orderId, payType, pickupCode);
        if (rows == 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单状态已变更，请刷新后重试");
        }
    }

    /**
     * 用户提交退票申请后，订单由已支付置为退款中。座位此时仍占用，
     * 待管理员审核通过（状态转 5）时再由触发器释放。
     */
    public void markRefunding(Long orderId, Long userId) {
        if (orderMapper.updateToRefunding(orderId, userId) == 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单状态已变更，请刷新后重试");
        }
    }

    private void insertOrderWithNoRetry(Order order) {
        for (int attempt = 1; attempt <= 3; attempt++) {
            order.setOrderNo("O" + LocalDateTime.now().format(ORDER_NO_TIME)
                    + String.format("%04d", RANDOM.nextInt(10000)));
            try {
                orderMapper.insert(order);
                return;
            } catch (DuplicateKeyException e) {
                order.setId(null);
            }
        }
        throw new BizException(ErrorCode.SYSTEM_ERROR, "订单号生成失败，请重新提交");
    }
}
