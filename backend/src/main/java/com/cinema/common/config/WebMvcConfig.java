package com.cinema.common.config;

import com.cinema.common.interceptor.AdminInterceptor;
import com.cinema.common.interceptor.JwtInterceptor;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import java.nio.file.Paths;

/**
 * Web 层配置：注册 JWT 拦截器、配置跨域。
 * 开发期前端走 Vite 代理，跨域配置仅作为直接访问时的兜底。
 */
@Configuration
@RequiredArgsConstructor
public class WebMvcConfig implements WebMvcConfigurer {

    private final JwtInterceptor jwtInterceptor;
    private final AdminInterceptor adminInterceptor;

    /** 上传文件根目录 */
    @Value("${app.upload-dir:./uploads}")
    private String uploadDir;

    /** 管理端接口的公共前缀，走独立令牌校验 */
    private static final String ADMIN_PREFIX = "/api/v1/admin/**";

    /** 无需登录即可访问的路径（影片浏览对游客开放） */
    private static final String[] WHITE_LIST = {
            "/api/v1/auth/login",
            "/api/v1/auth/register",
            "/api/v1/movies/**",
            "/api/v1/concessions/products",
            "/api/v1/schedules/**",
            "/api/v1/cinemas/**",
            "/v3/api-docs/**",
            "/swagger-ui/**",
            "/swagger-ui.html",
            "/error"
    };

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        // 用户端令牌：排除管理端前缀，管理端由自己的拦截器处理
        registry.addInterceptor(jwtInterceptor)
                .addPathPatterns("/api/**")
                .excludePathPatterns(WHITE_LIST)
                .excludePathPatterns(ADMIN_PREFIX);

        // 管理端令牌：登录接口开放，其余全部校验
        registry.addInterceptor(adminInterceptor)
                .addPathPatterns(ADMIN_PREFIX)
                .excludePathPatterns("/api/v1/admin/login");
    }

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
                .allowedOriginPatterns("*")
                .allowedMethods("GET", "POST", "PUT", "DELETE", "OPTIONS")
                .allowedHeaders("*")
                .allowCredentials(true)
                .maxAge(3600);
    }
    /**
     * 把 uploads 目录映射为 /uploads/** 静态资源，供海报等上传文件访问。
     */
    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        String location = Paths.get(uploadDir).toAbsolutePath().normalize().toUri().toString();
        registry.addResourceHandler("/uploads/**").addResourceLocations(location);
    }
}
