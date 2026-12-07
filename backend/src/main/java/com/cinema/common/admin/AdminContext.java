package com.cinema.common.admin;

/**
 * 当前请求的管理员上下文。由 AdminInterceptor 写入，请求结束时清理。
 */
public final class AdminContext {

    private static final ThreadLocal<AdminPrincipal> HOLDER = new ThreadLocal<>();

    private AdminContext() {
    }

    public static void set(AdminPrincipal principal) {
        HOLDER.set(principal);
    }

    public static boolean isPresent() {
        return HOLDER.get() != null;
    }

    public static AdminPrincipal get() {
        return HOLDER.get();
    }

    public static Long adminId() {
        AdminPrincipal p = HOLDER.get();
        return p == null ? null : p.getAdminId();
    }

    /** 超级管理员返回 null，表示不限影院 */
    public static Long cinemaId() {
        AdminPrincipal p = HOLDER.get();
        return p == null ? null : p.getCinemaId();
    }

    public static boolean isSuperAdmin() {
        AdminPrincipal p = HOLDER.get();
        return p != null && p.isSuperAdmin();
    }

    public static void clear() {
        HOLDER.remove();
    }
}
