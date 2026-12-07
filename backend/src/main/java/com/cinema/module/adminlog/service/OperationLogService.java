package com.cinema.module.adminlog.service;

import com.cinema.common.admin.AdminContext;
import com.cinema.common.result.PageResult;
import com.cinema.module.adminlog.entity.OperationLog;
import com.cinema.module.adminlog.mapper.OperationLogMapper;
import com.cinema.module.adminlog.vo.OperationLogVO;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

import java.util.List;

/**
 * 管理端操作日志。
 */
@Service
@RequiredArgsConstructor
public class OperationLogService {

    private final OperationLogMapper operationLogMapper;

    public void record(String opType, String target, String content) {
        Long adminId = AdminContext.adminId();
        if (adminId == null) {
            return;
        }
        OperationLog log = new OperationLog();
        log.setAdminId(adminId);
        log.setOpType(opType);
        log.setTarget(target);
        log.setContent(content);
        log.setIp(currentIp());
        operationLogMapper.insert(log);
    }

    public PageResult<OperationLogVO> page(Integer page, Integer size) {
        int p = page == null || page < 1 ? 1 : page;
        int s = size == null || size < 1 ? 20 : Math.min(size, 100);

        long total = operationLogMapper.count();
        if (total == 0) {
            return PageResult.of(0, p, s, List.of());
        }
        return PageResult.of(total, p, s, operationLogMapper.selectPage((p - 1) * s, s));
    }

    private String currentIp() {
        try {
            ServletRequestAttributes attrs =
                    (ServletRequestAttributes) RequestContextHolder.getRequestAttributes();
            if (attrs == null) {
                return null;
            }
            HttpServletRequest request = attrs.getRequest();
            String forwarded = request.getHeader("X-Forwarded-For");
            if (forwarded != null && !forwarded.isBlank()) {
                return forwarded.split(",")[0].trim();
            }
            return request.getRemoteAddr();
        } catch (Exception e) {
            return null;
        }
    }
}
