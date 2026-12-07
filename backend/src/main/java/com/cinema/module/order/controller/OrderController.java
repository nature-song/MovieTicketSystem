package com.cinema.module.order.controller;

import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.order.dto.CreateOrderDTO;
import com.cinema.module.order.service.OrderService;
import com.cinema.module.order.vo.OrderListItemVO;
import com.cinema.module.order.vo.OrderStatusCountVO;
import com.cinema.module.order.vo.OrderVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 订单接口，均需登录。
 */
@Tag(name = "订单", description = "创建订单、我的订单、订单详情")
@RestController
@RequestMapping("/api/v1/orders")
@RequiredArgsConstructor
public class OrderController {

    private final OrderService orderService;

    @Operation(summary = "创建订单（锁座，15 分钟内未支付自动取消）")
    @PostMapping
    public R<OrderVO> create(@RequestBody @Valid CreateOrderDTO dto) {
        return R.ok(orderService.create(UserContext.getUserId(), dto));
    }

    @Operation(summary = "我的订单（status 为空表示全部）")
    @GetMapping
    public R<PageResult<OrderListItemVO>> list(@RequestParam(required = false) Integer status,
                                               @RequestParam(defaultValue = "1") Integer page,
                                               @RequestParam(defaultValue = "10") Integer size) {
        return R.ok(orderService.page(UserContext.getUserId(), status, page, size));
    }

    @Operation(summary = "各状态订单数量")
    @GetMapping("/counts")
    public R<List<OrderStatusCountVO>> counts() {
        return R.ok(orderService.statusCounts(UserContext.getUserId()));
    }

    @Operation(summary = "取消未支付订单")
    @PutMapping("/{id}/cancel")
    public R<OrderVO> cancel(@PathVariable Long id) {
        return R.ok(orderService.cancel(UserContext.getUserId(), id));
    }

    @Operation(summary = "订单详情")
    @GetMapping("/{id}")
    public R<OrderVO> detail(@PathVariable Long id) {
        return R.ok(orderService.detail(UserContext.getUserId(), id));
    }
}
