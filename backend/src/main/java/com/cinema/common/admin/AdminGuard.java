package com.cinema.common.admin;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;

/**
 * 管理端权限校验。数据范围一律以服务端上下文为准，不采信前端参数。
 */
public final class AdminGuard {

    private AdminGuard() {
    }

    public static void requireSuperAdmin() {
        if (!AdminContext.isSuperAdmin()) {
            throw new BizException(ErrorCode.ADMIN_FORBIDDEN, "只有超级管理员可以执行该操作");
        }
    }

    /**
     * 影院管理员只能操作本影院数据；超级管理员不受限。
     */
    public static void requireCinemaAccess(Long cinemaId) {
        if (AdminContext.isSuperAdmin()) {
            return;
        }
        Long own = AdminContext.cinemaId();
        if (own == null || !own.equals(cinemaId)) {
            throw new BizException(ErrorCode.ADMIN_FORBIDDEN, "没有该影院的操作权限");
        }
    }

    /**
     * 列表查询时使用的影院过滤条件：超级管理员返回 null 表示全部。
     */
    public static Long scopeCinemaId(Long requested) {
        if (AdminContext.isSuperAdmin()) {
            return requested;
        }
        return AdminContext.cinemaId();
    }
}
