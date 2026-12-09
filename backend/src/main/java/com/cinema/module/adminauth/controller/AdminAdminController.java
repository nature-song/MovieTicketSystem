package com.cinema.module.adminauth.controller;

import com.cinema.common.admin.AdminGuard;
import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.R;
import com.cinema.module.adminauth.dto.AdminPasswordDTO;
import com.cinema.module.adminauth.dto.AdminSaveDTO;
import com.cinema.module.adminauth.service.AdminAuthService;
import com.cinema.module.adminauth.vo.AdminVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 管理员账号管理，仅超级管理员可用。
 */
@Tag(name = "管理端-管理员账号", description = "新增、启停与重置密码")
@RestController
@RequestMapping("/api/v1/admin/admins")
@RequiredArgsConstructor
public class AdminAdminController {

    private final AdminAuthService adminAuthService;

    @Operation(summary = "管理员列表")
    @GetMapping
    public R<List<AdminVO>> list() {
        AdminGuard.requireSuperAdmin();
        return R.ok(adminAuthService.list());
    }

    @Operation(summary = "新增管理员")
    @AuditLog(type = "ADMIN_CREATE", target = "管理员")
    @PostMapping
    public R<AdminVO> create(@RequestBody @Valid AdminSaveDTO dto) {
        AdminGuard.requireSuperAdmin();
        return R.ok(adminAuthService.create(dto));
    }

    @Operation(summary = "启用 / 停用")
    @AuditLog(type = "ADMIN_STATUS", target = "管理员")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        AdminGuard.requireSuperAdmin();
        adminAuthService.updateStatus(id, status);
        return R.ok();
    }

    @Operation(summary = "重置密码")
    @AuditLog(type = "ADMIN_PASSWORD", target = "管理员")
    @PutMapping("/{id}/password")
    public R<Void> resetPassword(@PathVariable Long id, @RequestBody @Valid AdminPasswordDTO dto) {
        AdminGuard.requireSuperAdmin();
        adminAuthService.resetPassword(id, dto.getPassword());
        return R.ok();
    }
}
