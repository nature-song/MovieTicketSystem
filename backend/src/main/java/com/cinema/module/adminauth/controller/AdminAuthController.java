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
 * 管理端认证接口。登录接口免校验，其余需管理员令牌。
 */
@Tag(name = "管理端-认证", description = "管理员登录")
@RestController
@RequestMapping("/api/v1/admin/auth")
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
