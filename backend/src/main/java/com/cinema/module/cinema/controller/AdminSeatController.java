package com.cinema.module.cinema.controller;

import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.R;
import com.cinema.module.cinema.dto.SeatUpdateDTO;
import com.cinema.module.cinema.vo.AdminSeatVO;
import com.cinema.module.cinema.service.AdminSeatService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * 管理端座位接口，对应接口清单 D-12。
 */
@Tag(name = "管理端-座位", description = "调整单个座位类型与启停")
@RestController
@RequestMapping("/api/v1/admin/seats")
@RequiredArgsConstructor
public class AdminSeatController {

    private final AdminSeatService adminSeatService;

    @Operation(summary = "座位详情")
    @GetMapping("/{id}")
    public R<AdminSeatVO> detail(@PathVariable Long id) {
        return R.ok(adminSeatService.detail(id));
    }

    @Operation(summary = "调整座位类型 / 启停（D-12）")
    @AuditLog(type = "SEAT_UPDATE", target = "座位")
    @PutMapping("/{id}")
    public R<AdminSeatVO> update(@PathVariable Long id, @RequestBody @Valid SeatUpdateDTO dto) {
        return R.ok(adminSeatService.update(id, dto));
    }
}
