package com.cinema.module.cinema.controller;

import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.R;
import com.cinema.module.cinema.dto.HallSaveDTO;
import com.cinema.module.cinema.entity.Seat;
import com.cinema.module.cinema.service.AdminSeatService;
import com.cinema.module.cinema.service.HallService;
import com.cinema.module.cinema.vo.AdminSeatVO;
import com.cinema.module.cinema.vo.HallVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "管理端-影厅", description = "影厅与座位维护")
@RestController
@RequestMapping("/api/v1/admin/halls")
@RequiredArgsConstructor
public class AdminHallController {

    private final HallService hallService;
    private final AdminSeatService adminSeatService;

    @Operation(summary = "影厅列表")
    @GetMapping
    public R<List<HallVO>> list(@RequestParam(required = false) Long cinemaId) {
        return R.ok(hallService.list(cinemaId));
    }

    @AuditLog(type = "HALL_CREATE", target = "影厅")
    @Operation(summary = "新增影厅并生成座位")
    @PostMapping
    public R<HallVO> create(@RequestBody @Valid HallSaveDTO dto) {
        return R.ok(hallService.create(dto));
    }

    @AuditLog(type = "HALL_UPDATE", target = "影厅")
    @Operation(summary = "编辑影厅名称与类型")
    @PutMapping("/{id}")
    public R<HallVO> update(@PathVariable Long id, @RequestBody @Valid HallSaveDTO dto) {
        return R.ok(hallService.update(id, dto));
    }

    @AuditLog(type = "HALL_STATUS", target = "影厅")
    @Operation(summary = "启用 / 停用")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        hallService.updateStatus(id, status);
        return R.ok();
    }

    @Operation(summary = "座位布局（含座位 ID 与启停状态，供管理端编辑）")
    @GetMapping("/{id}/seat-layout")
    public R<List<AdminSeatVO>> seatLayout(@PathVariable Long id) {
        return R.ok(adminSeatService.layout(id));
    }

    @Operation(summary = "查看影厅座位")
    @GetMapping("/{id}/seats")
    public R<List<Seat>> seats(@PathVariable Long id) {
        return R.ok(hallService.seats(id));
    }
}
