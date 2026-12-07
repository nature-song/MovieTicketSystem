package com.cinema.module.schedule.controller;

import com.cinema.common.result.R;
import com.cinema.module.schedule.dto.ScheduleBatchDTO;
import com.cinema.module.schedule.dto.ScheduleSaveDTO;
import com.cinema.module.schedule.service.AdminScheduleService;
import com.cinema.module.schedule.vo.ScheduleBatchResultVO;
import com.cinema.module.schedule.vo.ScheduleVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

/**
 * 排片管理接口，对应接口清单 E-01 至 E-04。
 */
@Tag(name = "管理端-排片", description = "场次查询、单条添加、批量生成、改价与停售")
@RestController
@RequestMapping("/api/v1/admin/schedules")
@RequiredArgsConstructor
public class AdminScheduleController {

    private final AdminScheduleService adminScheduleService;

    @Operation(summary = "场次列表（多条件）")
    @GetMapping
    public R<List<ScheduleVO>> list(
            @RequestParam(required = false) Long cinemaId,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate date,
            @RequestParam(required = false) Long movieId,
            @RequestParam(required = false) Long hallId,
            @RequestParam(required = false) Integer status) {
        return R.ok(adminScheduleService.list(cinemaId, date, movieId, hallId, status));
    }

    @Operation(summary = "单条添加场次")
    @PostMapping
    public R<ScheduleVO> create(@RequestBody @Valid ScheduleSaveDTO dto) {
        return R.ok(adminScheduleService.create(dto));
    }

    @Operation(summary = "批量生成场次（调用存储过程）")
    @PostMapping("/batch")
    public R<ScheduleBatchResultVO> batch(@RequestBody @Valid ScheduleBatchDTO dto) {
        return R.ok(adminScheduleService.batch(dto));
    }

    @Operation(summary = "单场次改价")
    @PutMapping("/{id}/price")
    public R<ScheduleVO> updatePrice(@PathVariable Long id, @RequestParam BigDecimal price) {
        return R.ok(adminScheduleService.updatePrice(id, price));
    }

    @Operation(summary = "停售 / 恢复")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        adminScheduleService.updateStatus(id, status);
        return R.ok();
    }
}
