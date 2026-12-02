package com.cinema.module.auth.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.util.JwtUtil;
import com.cinema.common.util.PasswordUtil;
import com.cinema.module.auth.dto.LoginDTO;
import com.cinema.module.auth.dto.RegisterDTO;
import com.cinema.module.auth.vo.LoginVO;
import com.cinema.module.user.entity.User;
import com.cinema.module.user.service.UserService;
import com.cinema.module.user.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * 认证业务：注册、登录、查询当前用户。
 * 用户数据统一走 UserService，不直接访问 UserMapper。
 */
@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserService userService;
    private final PasswordUtil passwordUtil;
    private final JwtUtil jwtUtil;

    @Transactional(rollbackFor = Exception.class)
    public UserVO register(RegisterDTO dto) {
        if (userService.phoneExists(dto.getPhone())) {
            throw new BizException(ErrorCode.PHONE_EXISTS, "该手机号已注册");
        }
        return userService.create(
                dto.getPhone(),
                passwordUtil.encode(dto.getPassword()),
                dto.getNickname());
    }

    public LoginVO login(LoginDTO dto) {
        User user = userService.findByPhone(dto.getPhone());

        // 手机号未注册与密码错误分开提示，方便用户判断该去注册还是找回密码。
        // 代价是暴露了手机号是否已注册，面向公众的开放注册产品通常可以接受。
        if (user == null) {
            throw new BizException(ErrorCode.ACCOUNT_NOT_FOUND, "该手机号尚未注册，请先注册");
        }
        if (!passwordUtil.matches(dto.getPassword(), user.getPassword())) {
            throw new BizException(ErrorCode.LOGIN_FAILED, "密码错误");
        }
        if (user.getStatus() != null && user.getStatus() == 0) {
            throw new BizException(ErrorCode.ACCOUNT_DISABLED, "账号已被冻结，请联系影院");
        }

        String token = jwtUtil.sign(user.getId(), "USER");
        UserVO vo = userService.getById(user.getId());
        return new LoginVO(token, vo);
    }

    public UserVO currentUser(Long userId) {
        UserVO vo = userService.getById(userId);
        if (vo == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED, "用户不存在");
        }
        return vo;
    }
}
