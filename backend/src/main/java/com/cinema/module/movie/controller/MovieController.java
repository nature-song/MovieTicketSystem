package com.cinema.module.movie.controller;

import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.module.movie.dto.MovieQueryDTO;
import com.cinema.module.movie.service.MovieService;
import com.cinema.module.movie.vo.MovieVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 影片查询接口，允许未登录浏览。
 */
@Tag(name = "影片", description = "影片列表与详情")
@RestController
@RequestMapping("/api/v1/movies")
@RequiredArgsConstructor
public class MovieController {

    private final MovieService movieService;

    @Operation(summary = "影片列表")
    @GetMapping
    public R<PageResult<MovieVO>> list(MovieQueryDTO query) {
        return R.ok(movieService.page(query));
    }

    @Operation(summary = "影片详情")
    @GetMapping("/{id}")
    public R<MovieVO> detail(@PathVariable Long id) {
        return R.ok(movieService.detail(id));
    }
}
