package com.cinema.module.concession.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.concession.dto.CreateConcessionDTO;
import com.cinema.module.concession.service.ConcessionService;
import com.cinema.module.concession.vo.ConcessionOrderVO;
import com.cinema.module.concession.vo.ProductVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 用户端卖品接口。卖品订单独立于电影票订单（方案 B）。
 */
@Tag(name = "卖品", description = "商品列表、下单、支付、取货码")
@RestController
@RequestMapping("/api/v1/concessions")
@RequiredArgsConstructor
public class ConcessionController {

    private final ConcessionService concessionService;

    @Operation(summary = "在售商品（按影院）")
    @GetMapping("/products")
    public R<List<ProductVO>> products(@RequestParam Long cinemaId) {
        return R.ok(concessionService.products(cinemaId, 1));
    }

    @Operation(summary = "创建卖品订单")
    @PostMapping("/orders")
    public R<ConcessionOrderVO> create(@RequestBody @Valid CreateConcessionDTO dto) {
        return R.ok(concessionService.create(UserContext.getUserId(), dto));
    }

    @Operation(summary = "我的卖品订单")
    @GetMapping("/orders")
    public R<List<ConcessionOrderVO>> myOrders(@RequestParam(required = false) Integer status) {
        return R.ok(concessionService.myOrders(UserContext.getUserId(), status));
    }

    @Operation(summary = "卖品订单详情")
    @GetMapping("/orders/{id}")
    public R<ConcessionOrderVO> detail(@PathVariable Long id) {
        return R.ok(concessionService.detail(UserContext.getUserId(), id));
    }

    @Operation(summary = "支付卖品订单（生成取货码）")
    @PostMapping("/orders/{id}/pay")
    public R<ConcessionOrderVO> pay(@PathVariable Long id) {
        return R.ok(concessionService.pay(UserContext.getUserId(), id));
    }

    @Operation(summary = "取消卖品订单（返还库存）")
    @PutMapping("/orders/{id}/cancel")
    public R<Void> cancel(@PathVariable Long id) {
        concessionService.cancel(UserContext.getUserId(), id);
        return R.ok();
    }
}
