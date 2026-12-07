package com.cinema.module.refund.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.refund.service.RefundService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 用户端退票申请，路径对应接口清单 C-06。
 */
@Tag(name = "退票", description = "用户申请退票")
@RestController
@RequestMapping("/api/v1/orders")
@RequiredArgsConstructor
public class RefundController {

    private final RefundService refundService;

    @Operation(summary = "申请退票（开场前 30 分钟，每月限 3 次）")
    @PostMapping("/{id}/refund")
    public R<Void> apply(@PathVariable Long id,
                         @RequestParam(required = false) String reason) {
        refundService.apply(UserContext.getUserId(), id, reason);
        return R.ok();
    }
}
