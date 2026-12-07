package com.cinema.module.cinema.controller;

import com.cinema.common.result.R;
import com.cinema.module.cinema.service.CinemaService;
import com.cinema.module.cinema.vo.CinemaVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 观众端影院列表，对应设计报告接口 B-03，无需登录。
 */
@Tag(name = "影院", description = "公开影院列表")
@RestController
@RequestMapping("/api/v1/cinemas")
@RequiredArgsConstructor
public class PublicCinemaController {

    private final CinemaService cinemaService;

    @Operation(summary = "营业中的影院列表")
    @GetMapping
    public R<List<CinemaVO>> list() {
        return R.ok(cinemaService.listOpen());
    }
}
