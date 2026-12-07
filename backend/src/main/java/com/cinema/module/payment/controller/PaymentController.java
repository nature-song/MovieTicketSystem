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
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * 支付接口，需登录。
 */
@Tag(name = "支付", description = "订单支付")
@RestController
@RequestMapping("/api/v1/payments")
@RequiredArgsConstructor
public class PaymentController {

    private final PaymentService paymentService;

    @Operation(summary = "支付订单（模拟渠道回调，成功后返回最新订单）")
    @PostMapping
    public R<OrderVO> pay(@RequestBody @Valid PayDTO dto) {
        return R.ok(paymentService.pay(UserContext.getUserId(), dto));
    }
}
