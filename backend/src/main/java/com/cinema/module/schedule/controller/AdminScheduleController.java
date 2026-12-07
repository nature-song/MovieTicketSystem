package com.cinema.module.schedule.controller;

import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.R;
import com.cinema.module.schedule.dto.AutoScheduleDTO;
import com.cinema.module.schedule.dto.ScheduleBatchDTO;
import com.cinema.module.schedule.dto.ScheduleSaveDTO;
import com.cinema.module.schedule.service.AdminScheduleService;
import com.cinema.module.schedule.vo.AutoScheduleResultVO;
import com.cinema.module.schedule.vo.FreeSlotVO;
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
 * 排片管理接口，对应接口清单 E-01 至 E-04，另补充空档查询与智能排片。
 */
@Tag(name = "管理端-排片", description = "场次查询、空档查询、单条添加、批量与智能排片、改价停售")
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

    @Operation(summary = "某影厅某天的已排场次与空闲时段")
    @GetMapping("/free-slots")
    public R<FreeSlotVO> freeSlots(
            @RequestParam Long hallId,
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate date) {
        return R.ok(adminScheduleService.freeSlots(hallId, date));
    }

    @AuditLog(type = "SCHEDULE_CREATE", target = "场次")
    @Operation(summary = "单条添加场次")
    @PostMapping
    public R<ScheduleVO> create(@RequestBody @Valid ScheduleSaveDTO dto) {
        return R.ok(adminScheduleService.create(dto));
    }

    @AuditLog(type = "SCHEDULE_BATCH", target = "场次")
    @Operation(summary = "批量生成场次（固定节奏，调用存储过程）")
    @PostMapping("/batch")
    public R<ScheduleBatchResultVO> batch(@RequestBody @Valid ScheduleBatchDTO dto) {
        return R.ok(adminScheduleService.batch(dto));
    }

    @AuditLog(type = "SCHEDULE_AUTO", target = "场次")
    @Operation(summary = "智能排片（自动寻找空档）")
    @PostMapping("/auto")
    public R<AutoScheduleResultVO> auto(@RequestBody @Valid AutoScheduleDTO dto) {
        return R.ok(adminScheduleService.autoCreate(dto));
    }

    @AuditLog(type = "SCHEDULE_PRICE", target = "场次")
    @Operation(summary = "单场次改价")
    @PutMapping("/{id}/price")
    public R<ScheduleVO> updatePrice(@PathVariable Long id, @RequestParam BigDecimal price) {
        return R.ok(adminScheduleService.updatePrice(id, price));
    }

    @AuditLog(type = "SCHEDULE_STATUS", target = "场次")
    @Operation(summary = "停售 / 恢复")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        adminScheduleService.updateStatus(id, status);
        return R.ok();
    }
}
