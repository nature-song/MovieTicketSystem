package com.cinema.module.refund.controller;

import com.cinema.common.admin.AdminContext;
import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.module.refund.dto.RefundAuditDTO;
import com.cinema.module.refund.service.RefundService;
import com.cinema.module.refund.vo.RefundVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 管理端退票审核，对应接口清单 E-07 与 E-08。
 */
@Tag(name = "管理端-退票", description = "退票申请列表与审核")
@RestController
@RequestMapping("/api/v1/admin/refunds")
@RequiredArgsConstructor
public class AdminRefundController {

    private final RefundService refundService;

    @Operation(summary = "退票申请列表")
    @GetMapping
    public R<PageResult<RefundVO>> list(@RequestParam(required = false) Integer status,
                                        @RequestParam(required = false) Long cinemaId,
                                        @RequestParam(defaultValue = "1") Integer page,
                                        @RequestParam(defaultValue = "10") Integer size) {
        return R.ok(refundService.page(status, cinemaId, page, size));
    }

    @Operation(summary = "审核退票（调用存储过程）")
    @AuditLog(type = "REFUND_AUDIT", target = "退票申请")
    @PostMapping("/{id}/audit")
    public R<Void> audit(@PathVariable Long id, @RequestBody @Valid RefundAuditDTO dto) {
        refundService.audit(AdminContext.adminId(), id, dto);
        return R.ok();
    }
}
