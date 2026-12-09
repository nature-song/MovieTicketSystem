package com.cinema.module.stats.controller;

import com.cinema.common.result.R;
import com.cinema.module.stats.service.StatsService;
import com.cinema.module.stats.vo.AttendanceSummaryVO;
import com.cinema.module.stats.vo.DailyBoxOfficeVO;
import com.cinema.module.stats.vo.MovieBoxOfficeVO;
import com.cinema.module.stats.vo.StatsOverviewVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@Tag(name = "管理端-统计", description = "经营数据")
@RestController
@RequestMapping("/api/v1/admin/stats")
@RequiredArgsConstructor
public class AdminStatsController {

    private final StatsService statsService;

    @Operation(summary = "首页概览：今日票房、订单、人次与本月票房")
    @GetMapping("/overview")
    public R<StatsOverviewVO> overview() {
        return R.ok(statsService.overview());
    }

    @Operation(summary = "每日票房趋势（E-09）")
    @GetMapping("/box-office")
    public R<List<DailyBoxOfficeVO>> boxOffice(@RequestParam(required = false) Integer days) {
        return R.ok(statsService.dailyBoxOffice(days));
    }

    @Operation(summary = "上座率统计（E-10）")
    @GetMapping("/attendance")
    public R<AttendanceSummaryVO> attendance(@RequestParam(required = false) Integer days,
                                             @RequestParam(required = false) Integer limit) {
        return R.ok(statsService.attendance(days, limit));
    }

    @Operation(summary = "影片票房排行")
    @GetMapping("/movies")
    public R<List<MovieBoxOfficeVO>> movies(@RequestParam(required = false) Integer days) {
        return R.ok(statsService.movieBoxOffice(days));
    }
}
