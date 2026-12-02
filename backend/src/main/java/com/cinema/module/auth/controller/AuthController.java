package com.cinema.module.auth.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.auth.dto.LoginDTO;
import com.cinema.module.auth.dto.RegisterDTO;
import com.cinema.module.auth.service.AuthService;
import com.cinema.module.auth.vo.LoginVO;
import com.cinema.module.user.vo.UserVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 认证接口。Controller 只负责接收参数、调用 Service、包装响应。
 */
@Tag(name = "认证", description = "注册、登录、当前用户")
@RestController
@RequestMapping("/api/v1/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;

    @Operation(summary = "用户注册")
    @PostMapping("/register")
    public R<UserVO> register(@RequestBody @Valid RegisterDTO dto) {
        return R.ok(authService.register(dto));
    }

    @Operation(summary = "用户登录")
    @PostMapping("/login")
    public R<LoginVO> login(@RequestBody @Valid LoginDTO dto) {
        return R.ok(authService.login(dto));
    }

    @Operation(summary = "获取当前登录用户")
    @GetMapping("/me")
    public R<UserVO> me() {
        return R.ok(authService.currentUser(UserContext.getUserId()));
    }
}
