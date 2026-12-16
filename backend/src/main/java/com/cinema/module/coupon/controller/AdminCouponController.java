package com.cinema.module.coupon.controller;

import com.cinema.common.admin.AdminGuard;
import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.module.coupon.dto.CouponSaveDTO;
import com.cinema.module.coupon.service.AdminCouponService;
import com.cinema.module.coupon.vo.AdminCouponVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * 管理端优惠券模板管理。
 *
 * 券是平台级资源（可全场通用，也可指定影片），因此仅超级管理员可管理；
 * 影院管理员看不到该菜单，直接调接口会返回 2002。
 */
@Tag(name = "管理端-优惠券", description = "券模板新建、编辑、上下架与效果统计")
@RestController
@RequestMapping("/api/v1/admin/coupons")
@RequiredArgsConstructor
public class AdminCouponController {

    private final AdminCouponService adminCouponService;

    @Operation(summary = "优惠券列表（含领取与核销统计）")
    @GetMapping
    public R<PageResult<AdminCouponVO>> page(@RequestParam(required = false) String keyword,
                                             @RequestParam(required = false) Integer status,
                                             @RequestParam(defaultValue = "1") Integer page,
                                             @RequestParam(defaultValue = "10") Integer size) {
        AdminGuard.requireSuperAdmin();
        return R.ok(adminCouponService.page(keyword, status, page, size));
    }

    @Operation(summary = "新建优惠券")
    @AuditLog(type = "COUPON_CREATE", target = "优惠券")
    @PostMapping
    public R<AdminCouponVO> create(@RequestBody @Valid CouponSaveDTO dto) {
        AdminGuard.requireSuperAdmin();
        return R.ok(adminCouponService.create(dto));
    }

    @Operation(summary = "编辑优惠券")
    @AuditLog(type = "COUPON_UPDATE", target = "优惠券")
    @PutMapping("/{id}")
    public R<AdminCouponVO> update(@PathVariable Long id, @RequestBody @Valid CouponSaveDTO dto) {
        AdminGuard.requireSuperAdmin();
        return R.ok(adminCouponService.update(id, dto));
    }

    @Operation(summary = "上架 / 下架")
    @AuditLog(type = "COUPON_STATUS", target = "优惠券")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        AdminGuard.requireSuperAdmin();
        adminCouponService.updateStatus(id, status);
        return R.ok();
    }
}
