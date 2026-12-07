package com.cinema.module.movie.controller;

import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.module.movie.dto.MovieSaveDTO;
import com.cinema.module.movie.service.MovieService;
import com.cinema.module.movie.vo.MovieVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

/**
 * 影片管理接口。仅超级管理员可增删改，影院管理员只读。
 */
@Tag(name = "管理端-影片", description = "影片维护与海报上传")
@RestController
@RequestMapping("/api/v1/admin/movies")
@RequiredArgsConstructor
public class AdminMovieController {

    private final MovieService movieService;

    @Operation(summary = "影片列表（含已下架）")
    @GetMapping
    public R<PageResult<MovieVO>> list(@RequestParam(required = false) String keyword,
                                       @RequestParam(required = false) Integer status,
                                       @RequestParam(required = false) String period,
                                       @RequestParam(defaultValue = "1") Integer page,
                                       @RequestParam(defaultValue = "10") Integer size) {
        return R.ok(movieService.adminPage(keyword, status, period, page, size));
    }

    @Operation(summary = "新增影片（超级管理员）")
    @PostMapping
    public R<MovieVO> create(@RequestBody @Valid MovieSaveDTO dto) {
        return R.ok(movieService.create(dto));
    }

    @Operation(summary = "编辑影片（超级管理员）")
    @PutMapping("/{id}")
    public R<MovieVO> update(@PathVariable Long id, @RequestBody @Valid MovieSaveDTO dto) {
        return R.ok(movieService.update(id, dto));
    }

    @Operation(summary = "上架 / 下架（超级管理员）")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        movieService.updateStatus(id, status);
        return R.ok();
    }

    @Operation(summary = "上传海报（超级管理员）")
    @PostMapping("/{id}/poster")
    public R<String> uploadPoster(@PathVariable Long id, @RequestParam("file") MultipartFile file) {
        return R.ok(movieService.uploadPoster(id, file));
    }
}
