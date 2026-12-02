package com.cinema.module.order.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.order.dto.CreateOrderDTO;
import com.cinema.module.order.service.OrderService;
import com.cinema.module.order.vo.OrderVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 订单接口，均需登录。
 */
@Tag(name = "订单", description = "创建订单与订单详情")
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

    @Operation(summary = "订单详情")
    @GetMapping("/{id}")
    public R<OrderVO> detail(@PathVariable Long id) {
        return R.ok(orderService.detail(UserContext.getUserId(), id));
    }
}
