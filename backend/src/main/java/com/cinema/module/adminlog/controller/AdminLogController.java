package com.cinema.module.adminlog.controller;

import com.cinema.common.result.PageResult;
import com.cinema.common.result.R;
import com.cinema.module.adminlog.service.OperationLogService;
import com.cinema.module.adminlog.vo.OperationLogVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "管理端-操作日志", description = "后台操作留痕查询")
@RestController
@RequestMapping("/api/v1/admin/logs")
@RequiredArgsConstructor
public class AdminLogController {

    private final OperationLogService operationLogService;

    @Operation(summary = "操作日志列表")
    @GetMapping
    public R<PageResult<OperationLogVO>> list(@RequestParam(defaultValue = "1") Integer page,
                                              @RequestParam(defaultValue = "20") Integer size) {
        return R.ok(operationLogService.page(page, size));
    }
}
