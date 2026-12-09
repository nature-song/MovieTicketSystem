package com.cinema.module.comment.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.comment.dto.CommentCreateDTO;
import com.cinema.module.comment.service.CommentService;
import com.cinema.module.comment.vo.CommentEligibilityVO;
import com.cinema.module.comment.vo.CommentVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 影片评价接口。
 *
 * 公开列表放在 /movies/{id}/comments 下（允许未登录浏览），
 * 发表与资格查询放在 /comments 下（需要登录）。
 */
@Tag(name = "影片评价", description = "评论列表、评价资格与发表评价")
@RestController
@RequiredArgsConstructor
public class MovieCommentController {

    private final CommentService commentService;

    @Operation(summary = "影片评论列表（仅已通过审核）")
    @GetMapping("/api/v1/movies/{movieId}/comments")
    public R<List<CommentVO>> list(@PathVariable Long movieId) {
        return R.ok(commentService.listByMovie(movieId));
    }

    @Operation(summary = "当前用户的评价资格")
    @GetMapping("/api/v1/comments/eligibility")
    public R<CommentEligibilityVO> eligibility(@RequestParam Long movieId) {
        return R.ok(commentService.eligibility(UserContext.getUserId(), movieId));
    }

    @Operation(summary = "发表评价（每人每片限一条）")
    @PostMapping("/api/v1/comments")
    public R<CommentVO> create(@RequestBody @Valid CommentCreateDTO dto) {
        return R.ok(commentService.create(UserContext.getUserId(), dto));
    }
}
