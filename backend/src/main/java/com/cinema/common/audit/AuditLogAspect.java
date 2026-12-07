package com.cinema.common.audit;

import com.cinema.common.admin.AdminContext;
import com.cinema.module.adminlog.service.OperationLogService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.aspectj.lang.JoinPoint;
import org.aspectj.lang.annotation.AfterReturning;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

import java.util.Arrays;
import java.util.stream.Collectors;

/**
 * 管理端写操作留痕。
 *
 * 只在方法成功返回后记录，失败的请求不写日志；
 * 写日志失败不能影响主流程，因此内部吞掉异常。
 */
@Slf4j
@Aspect
@Component
@RequiredArgsConstructor
public class AuditLogAspect {

    private static final int MAX_CONTENT = 400;

    private final OperationLogService operationLogService;

    @AfterReturning(pointcut = "@annotation(auditLog)", returning = "result")
    public void afterReturning(JoinPoint joinPoint, AuditLog auditLog, Object result) {
        if (!AdminContext.isPresent()) {
            return;
        }
        try {
            String content = buildContent(joinPoint);
            operationLogService.record(auditLog.type(), auditLog.target(), content);
        } catch (Exception e) {
            log.warn("写操作日志失败: {}", e.getMessage());
        }
    }

    private String buildContent(JoinPoint joinPoint) {
        String method = joinPoint.getSignature().getName();
        String args = Arrays.stream(joinPoint.getArgs())
                .filter(a -> a != null && !(a instanceof jakarta.servlet.http.HttpServletRequest))
                .map(String::valueOf)
                .collect(Collectors.joining(", "));
        String content = method + "(" + args + ")";
        return content.length() > MAX_CONTENT ? content.substring(0, MAX_CONTENT) + "…" : content;
    }
}
