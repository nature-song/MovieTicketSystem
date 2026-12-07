package com.cinema.module.cinema.controller;

import com.cinema.common.audit.AuditLog;
import com.cinema.common.result.R;
import com.cinema.module.cinema.dto.CinemaSaveDTO;
import com.cinema.module.cinema.service.CinemaService;
import com.cinema.module.cinema.vo.CinemaVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "管理端-影院", description = "影院维护")
@RestController
@RequestMapping("/api/v1/admin/cinemas")
@RequiredArgsConstructor
public class AdminCinemaController {

    private final CinemaService cinemaService;

    @Operation(summary = "影院列表")
    @GetMapping
    public R<List<CinemaVO>> list() {
        return R.ok(cinemaService.list());
    }

    @AuditLog(type = "CINEMA_CREATE", target = "影院")
    @Operation(summary = "新增影院（超级管理员）")
    @PostMapping
    public R<CinemaVO> create(@RequestBody @Valid CinemaSaveDTO dto) {
        return R.ok(cinemaService.create(dto));
    }

    @AuditLog(type = "CINEMA_UPDATE", target = "影院")
    @Operation(summary = "编辑影院")
    @PutMapping("/{id}")
    public R<CinemaVO> update(@PathVariable Long id, @RequestBody @Valid CinemaSaveDTO dto) {
        return R.ok(cinemaService.update(id, dto));
    }

    @AuditLog(type = "CINEMA_STATUS", target = "影院")
    @Operation(summary = "启用 / 停业（超级管理员）")
    @PutMapping("/{id}/status")
    public R<Void> updateStatus(@PathVariable Long id, @RequestParam Integer status) {
        cinemaService.updateStatus(id, status);
        return R.ok();
    }
}
