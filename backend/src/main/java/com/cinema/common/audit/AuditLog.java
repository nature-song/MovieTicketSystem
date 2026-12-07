package com.cinema.common.audit;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * 标记需要记录操作日志的管理端写操作。
 * 由 AuditLogAspect 在方法成功返回后写入 t_operation_log。
 */
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface AuditLog {

    /** 操作类型，如 MOVIE_UPDATE */
    String type();

    /** 操作对象，如 影片 */
    String target();
}
