package com.cinema.module.order.service;

import com.cinema.common.admin.AdminContext;
import com.cinema.common.admin.AdminGuard;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.result.PageResult;
import com.cinema.module.coupon.service.CouponService;
import com.cinema.module.order.dto.AdminOrderQueryDTO;
import com.cinema.module.order.mapper.OrderMapper;
import com.cinema.module.order.vo.AdminOrderVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

/**
 * 管理端订单管理。
 *
 * 影院管理员只能看到本影院订单：查询条件里的 cinemaId 一律由服务端覆盖，
 * 不采信前端传值。
 */
@Service
@RequiredArgsConstructor
public class AdminOrderService {

    private final OrderMapper orderMapper;
    private final CouponService couponService;

    public PageResult<AdminOrderVO> page(AdminOrderQueryDTO query) {
        Long scope = AdminGuard.scopeCinemaId(query.getCinemaId());
        query.setCinemaId(scope);

        int p = query.getPage() == null || query.getPage() < 1 ? 1 : query.getPage();
        int s = query.getSize() == null || query.getSize() < 1 ? 10 : Math.min(query.getSize(), 100);
        query.setPage(p);
        query.setSize(s);

        long total = orderMapper.countAdmin(query);
        if (total == 0) {
            return PageResult.of(0, p, s, List.of());
        }
        List<AdminOrderVO> records = orderMapper.selectAdminPage(query, (p - 1) * s, s);
        return PageResult.of(total, p, s, records);
    }

    public AdminOrderVO detail(Long id) {
        AdminOrderVO vo = orderMapper.selectAdminDetail(id);
        if (vo == null) {
            throw new BizException(ErrorCode.ORDER_NOT_FOUND, "订单不存在");
        }
        AdminGuard.requireCinemaAccess(vo.getCinemaId());
        return vo;
    }

    /** 代客取消未支付订单，触发器释放座位 */
    @Transactional(rollbackFor = Exception.class)
    public void cancel(Long id) {
        AdminOrderVO vo = detail(id);
        if (vo.getStatus() != 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "只有待支付订单可以取消");
        }
        if (orderMapper.updateToCancelledByAdmin(id) == 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单状态已变更，请刷新后重试");
        }
        couponService.releaseByOrderId(id);
    }

    /** 取票码核销：已支付转为已完成 */
    @Transactional(rollbackFor = Exception.class)
    public void verify(Long id) {
        AdminOrderVO vo = detail(id);
        if (vo.getStatus() != 1) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "只有已支付订单可以核销");
        }
        if (orderMapper.updateToCompleted(id) == 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单状态已变更，请刷新后重试");
        }
    }
}
