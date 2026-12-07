package com.cinema.module.adminauth.controller;

import com.cinema.common.admin.AdminContext;
import com.cinema.common.result.R;
import com.cinema.module.adminauth.dto.AdminLoginDTO;
import com.cinema.module.adminauth.service.AdminAuthService;
import com.cinema.module.adminauth.vo.AdminLoginVO;
import com.cinema.module.adminauth.vo.AdminVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 管理端认证。
 * 路径与系统设计报告 3.4 节接口清单 D-01 保持一致：POST /api/v1/admin/login。
 */
@Tag(name = "管理端-认证", description = "管理员登录")
@RestController
@RequestMapping("/api/v1/admin")
@RequiredArgsConstructor
public class AdminAuthController {

    private final AdminAuthService adminAuthService;

    @Operation(summary = "管理员登录")
    @PostMapping("/login")
    public R<AdminLoginVO> login(@RequestBody @Valid AdminLoginDTO dto) {
        return R.ok(adminAuthService.login(dto));
    }

    @Operation(summary = "当前管理员信息")
    @GetMapping("/me")
    public R<AdminVO> me() {
        return R.ok(adminAuthService.currentAdmin(AdminContext.adminId()));
    }
}
