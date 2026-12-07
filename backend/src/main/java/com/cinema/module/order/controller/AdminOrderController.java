package com.cinema.module.order.controller;

import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.module.order.dto.AdminOrderQueryDTO;
import com.cinema.module.order.service.AdminOrderService;
import com.cinema.module.order.vo.AdminOrderVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 管理端订单接口，对应接口清单 E-05 与 E-06，另补充取消与核销。
 */
@Tag(name = "管理端-订单", description = "订单查询、代客取消、取票码核销")
@RestController
@RequestMapping("/api/v1/admin/orders")
@RequiredArgsConstructor
public class AdminOrderController {

    private final AdminOrderService adminOrderService;

    @Operation(summary = "订单列表（多条件）")
    @GetMapping
    public R<PageResult<AdminOrderVO>> list(AdminOrderQueryDTO query) {
        return R.ok(adminOrderService.page(query));
    }

    @Operation(summary = "订单详情")
    @GetMapping("/{id}")
    public R<AdminOrderVO> detail(@PathVariable Long id) {
        return R.ok(adminOrderService.detail(id));
    }

    @Operation(summary = "代客取消未支付订单")
    @AuditLog(type = "ORDER_CANCEL", target = "订单")
    @PutMapping("/{id}/cancel")
    public R<Void> cancel(@PathVariable Long id) {
        adminOrderService.cancel(id);
        return R.ok();
    }

    @Operation(summary = "取票码核销")
    @AuditLog(type = "ORDER_VERIFY", target = "订单")
    @PutMapping("/{id}/verify")
    public R<Void> verify(@PathVariable Long id) {
        adminOrderService.verify(id);
        return R.ok();
    }
}
