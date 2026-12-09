package com.cinema.module.concession.controller;

import com.cinema.common.admin.AdminGuard;
import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.R;
import com.cinema.module.concession.entity.Product;
import com.cinema.module.concession.mapper.ConcessionMapper;
import com.cinema.module.concession.service.ConcessionService;
import com.cinema.module.concession.vo.ConcessionOrderVO;
import com.cinema.module.concession.vo.ProductVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 管理端卖品：商品管理、订单查询与核销。
 */
@Tag(name = "管理端-卖品", description = "商品管理、卖品订单与核销")
@RestController
@RequestMapping("/api/v1/admin/concessions")
@RequiredArgsConstructor
public class AdminConcessionController {

    private final ConcessionService concessionService;
    private final ConcessionMapper concessionMapper;

    @Operation(summary = "商品列表（本影院）")
    @GetMapping("/products")
    public R<List<ProductVO>> products(@RequestParam Long cinemaId) {
        return R.ok(concessionService.products(cinemaId, null));
    }

    @Operation(summary = "卖品订单列表")
    @GetMapping("/orders")
    public R<List<ConcessionOrderVO>> orders(@RequestParam(required = false) Long cinemaId,
                                             @RequestParam(required = false) Integer status) {
        return R.ok(concessionService.adminOrders(cinemaId, status));
    }

    @Operation(summary = "核销取货码")
    @AuditLog(type = "CONCESSION_VERIFY", target = "卖品订单")
    @PutMapping("/orders/{id}/verify")
    public R<Void> verify(@PathVariable Long id) {
        concessionService.verify(id);
        return R.ok();
    }
}
