package com.cinema.common.interceptor;

import com.cinema.common.admin.AdminContext;
import com.cinema.common.admin.AdminPrincipal;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.util.JwtUtil;
import io.jsonwebtoken.Claims;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

import java.nio.charset.StandardCharsets;

/**
 * 管理端令牌校验。普通用户令牌在这里会被拒绝，避免越权访问后台接口。
 */
@Component
@RequiredArgsConstructor
public class AdminInterceptor implements HandlerInterceptor {

    private final JwtUtil jwtUtil;

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws Exception {
        if ("OPTIONS".equalsIgnoreCase(request.getMethod())) {
            return true;
        }

        String header = request.getHeader("Authorization");
        if (header == null || !header.startsWith("Bearer ")) {
            write(response, HttpServletResponse.SC_UNAUTHORIZED, ErrorCode.UNAUTHORIZED, "请先登录管理后台");
            return false;
        }

        try {
            Claims claims = jwtUtil.parse(header.substring(7).trim());
            if (!"ADMIN".equals(claims.get("role", String.class))) {
                write(response, HttpServletResponse.SC_FORBIDDEN, ErrorCode.ADMIN_FORBIDDEN, "没有管理权限");
                return false;
            }

            Long adminId = Long.valueOf(claims.getSubject());
            Long cinemaId = claims.get("cinemaId", Long.class);
            Integer adminRole = claims.get("adminRole", Integer.class);
            if (cinemaId != null && cinemaId == 0L) {
                cinemaId = null;
            }
            AdminContext.set(new AdminPrincipal(adminId, cinemaId, adminRole));
            return true;
        } catch (Exception e) {
            write(response, HttpServletResponse.SC_UNAUTHORIZED, ErrorCode.UNAUTHORIZED, "登录已过期，请重新登录");
            return false;
        }
    }

    @Override
    public void afterCompletion(HttpServletRequest request, HttpServletResponse response, Object handler, Exception ex) {
        AdminContext.clear();
    }

    private void write(HttpServletResponse response, int httpStatus, int code, String message) throws Exception {
        response.setStatus(httpStatus);
        response.setCharacterEncoding(StandardCharsets.UTF_8.name());
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);
        response.getWriter().write(
                "{\"code\":" + code + ",\"message\":\"" + message + "\",\"data\":null}");
    }
}
