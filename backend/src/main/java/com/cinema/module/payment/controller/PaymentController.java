package com.cinema.module.payment.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.order.vo.OrderVO;
import com.cinema.module.payment.dto.PayDTO;
import com.cinema.module.payment.service.PaymentService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 支付接口。
 *
 * 路径按系统设计报告 C-05 定在订单资源下：POST /api/v1/orders/{id}/pay，
 * 这里复用订单前缀，避免出现 /payments 这种报告里没有的资源。
 */
@Tag(name = "支付", description = "订单支付")
@RestController
@RequestMapping("/api/v1/orders")
@RequiredArgsConstructor
public class PaymentController {

    private final PaymentService paymentService;

    @Operation(summary = "支付订单（模拟渠道回调，成功后返回最新订单）")
    @PostMapping("/{id}/pay")
    public R<OrderVO> pay(@PathVariable Long id, @RequestBody @Valid PayDTO dto) {
        dto.setOrderId(id);
        return R.ok(paymentService.pay(UserContext.getUserId(), dto));
    }
}
