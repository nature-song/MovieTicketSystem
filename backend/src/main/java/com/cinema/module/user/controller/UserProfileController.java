package com.cinema.module.user.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.user.dto.PasswordChangeDTO;
import com.cinema.module.user.dto.ProfileUpdateDTO;
import com.cinema.module.user.service.UserProfileService;
import com.cinema.module.user.vo.UserProfileVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.bind.annotation.RequestParam;

/**
 * 个人资料接口，对应接口清单 A-05、A-06、A-07。
 */
@Tag(name = "个人资料", description = "查看与修改个人资料、修改登录密码")
@RestController
@RequestMapping("/api/v1/user")
@RequiredArgsConstructor
public class UserProfileController {

    private final UserProfileService userProfileService;

    @Operation(summary = "查看个人资料（A-05）")
    @GetMapping("/profile")
    public R<UserProfileVO> profile() {
        return R.ok(userProfileService.get(UserContext.getUserId()));
    }

    @Operation(summary = "修改个人资料（A-06）")
    @PutMapping("/profile")
    public R<UserProfileVO> updateProfile(@RequestBody @Valid ProfileUpdateDTO dto) {
        return R.ok(userProfileService.update(UserContext.getUserId(), dto));
    }

    @Operation(summary = "上传头像")
    @PostMapping("/avatar")
    public R<UserProfileVO> uploadAvatar(@RequestParam("file") org.springframework.web.multipart.MultipartFile file) {
        return R.ok(userProfileService.updateAvatar(UserContext.getUserId(), file));
    }

    @Operation(summary = "修改登录密码（A-07）")
    @PutMapping("/password")
    public R<Void> changePassword(@RequestBody @Valid PasswordChangeDTO dto) {
        userProfileService.changePassword(UserContext.getUserId(), dto);
        return R.ok();
    }
}
