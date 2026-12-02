package com.cinema.module.schedule.controller;

import com.cinema.common.result.R;
import com.cinema.module.schedule.dto.ScheduleQueryDTO;
import com.cinema.module.schedule.service.ScheduleService;
import com.cinema.module.schedule.vo.ScheduleVO;
import com.cinema.module.schedule.vo.SeatMapVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 场次与座位查询接口，允许未登录浏览。
 */
@Tag(name = "场次", description = "场次列表、详情与座位图")
@RestController
@RequestMapping("/api/v1/schedules")
@RequiredArgsConstructor
public class ScheduleController {

    private final ScheduleService scheduleService;

    @Operation(summary = "按影片与日期查询场次")
    @GetMapping
    public R<List<ScheduleVO>> list(ScheduleQueryDTO query) {
        return R.ok(scheduleService.listByMovie(query));
    }

    @Operation(summary = "场次详情")
    @GetMapping("/{id}")
    public R<ScheduleVO> detail(@PathVariable Long id) {
        return R.ok(scheduleService.detail(id));
    }

    @Operation(summary = "场次座位图")
    @GetMapping("/{id}/seats")
    public R<SeatMapVO> seats(@PathVariable Long id) {
        return R.ok(scheduleService.seatMap(id));
    }
}
