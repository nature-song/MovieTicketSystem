package com.cinema.module.user.controller;

import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.module.user.service.UserAdminService;
import com.cinema.module.user.vo.AdminUserVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@Tag(name = "管理端-用户", description = "用户查询与冻结")
@RestController
@RequestMapping("/api/v1/admin/users")
@RequiredArgsConstructor
public class AdminUserController {

    private final UserAdminService userAdminService;

    @Operation(summary = "用户列表")
    @GetMapping
    public R<PageResult<AdminUserVO>> list(@RequestParam(required = false) String keyword,
                                           @RequestParam(defaultValue = "1") Integer page,
                                           @RequestParam(defaultValue = "10") Integer size) {
        return R.ok(userAdminService.page(keyword, page, size));
    }

    @Operation(summary = "冻结 / 解冻")
    @AuditLog(type = "USER_STATUS", target = "用户")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        userAdminService.updateStatus(id, status);
        return R.ok();
    }
}
