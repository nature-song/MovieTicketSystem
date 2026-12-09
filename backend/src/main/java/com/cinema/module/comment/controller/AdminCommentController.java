package com.cinema.module.comment.controller;

import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.module.comment.service.CommentAdminService;
import com.cinema.module.comment.vo.CommentAdminVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@Tag(name = "管理端-评论", description = "评论审核")
@RestController
@RequestMapping("/api/v1/admin/comments")
@RequiredArgsConstructor
public class AdminCommentController {

    private final CommentAdminService commentAdminService;

    @Operation(summary = "评论列表")
    @GetMapping
    public R<PageResult<CommentAdminVO>> list(@RequestParam(required = false) Integer status,
                                              @RequestParam(defaultValue = "1") Integer page,
                                              @RequestParam(defaultValue = "10") Integer size) {
        return R.ok(commentAdminService.page(status, page, size));
    }

    @Operation(summary = "通过 / 拒绝")
    @AuditLog(type = "COMMENT_AUDIT", target = "评论")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        commentAdminService.updateStatus(id, status);
        return R.ok();
    }
}
