package com.cinema.common.interceptor;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.util.JwtUtil;
import com.cinema.common.util.UserContext;
import io.jsonwebtoken.Claims;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

import java.nio.charset.StandardCharsets;

/**
 * JWT 拦截器：校验 Authorization 头，解析出的用户信息写入 UserContext。
 * 校验失败直接返回 401，避免异常在拦截器阶段被吞掉。
 */
@Component
@RequiredArgsConstructor
public class JwtInterceptor implements HandlerInterceptor {

    private final JwtUtil jwtUtil;

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws Exception {
        // 放行预检请求
        if ("OPTIONS".equalsIgnoreCase(request.getMethod())) {
            return true;
        }

        String header = request.getHeader("Authorization");
        if (header == null || !header.startsWith("Bearer ")) {
            writeUnauthorized(response, "未登录，请先登录");
            return false;
        }

        String token = header.substring(7).trim();
        try {
            Claims claims = jwtUtil.parse(token);
            String role = claims.get("role", String.class);
            // 管理员令牌不能用于用户端接口，避免越权
            if (!"USER".equals(role)) {
                writeUnauthorized(response, "请使用观众账号登录");
                return false;
            }
            UserContext.set(Long.valueOf(claims.getSubject()), role);
            return true;
        } catch (Exception e) {
            writeUnauthorized(response, "登录已过期，请重新登录");
            return false;
        }
    }

    @Override
    public void afterCompletion(HttpServletRequest request, HttpServletResponse response, Object handler, Exception ex) {
        UserContext.clear();
    }

    private void writeUnauthorized(HttpServletResponse response, String message) throws Exception {
        response.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
        response.setCharacterEncoding(StandardCharsets.UTF_8.name());
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);
        String body = "{\"code\":" + ErrorCode.UNAUTHORIZED
                + ",\"message\":\"" + message + "\",\"data\":null}";
        response.getWriter().write(body);
    }
}
