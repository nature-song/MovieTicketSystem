package com.cinema.module.movie.controller;

import com.cinema.common.audit.AuditLog;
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

    @AuditLog(type = "MOVIE_CREATE", target = "影片")
    @Operation(summary = "新增影片（超级管理员）")
    @PostMapping
    public R<MovieVO> create(@RequestBody @Valid MovieSaveDTO dto) {
        return R.ok(movieService.create(dto));
    }

    @AuditLog(type = "MOVIE_UPDATE", target = "影片")
    @Operation(summary = "编辑影片（超级管理员）")
    @PutMapping("/{id}")
    public R<MovieVO> update(@PathVariable Long id, @RequestBody @Valid MovieSaveDTO dto) {
        return R.ok(movieService.update(id, dto));
    }

    @AuditLog(type = "MOVIE_STATUS", target = "影片")
    @Operation(summary = "上架 / 下架（超级管理员）")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        movieService.updateStatus(id, status);
        return R.ok();
    }

    @AuditLog(type = "MOVIE_RELEASE", target = "影片")
    @Operation(summary = "立即上映（把上映日期改为今天）")
    @PutMapping("/{id}/release")
    public R<MovieVO> release(@PathVariable Long id) {
        return R.ok(movieService.release(id));
    }

    @AuditLog(type = "MOVIE_POSTER", target = "影片")
    @Operation(summary = "上传海报（超级管理员）")
    @PostMapping("/{id}/poster")
    public R<String> uploadPoster(@PathVariable Long id, @RequestParam("file") MultipartFile file) {
        return R.ok(movieService.uploadPoster(id, file));
    }
}
