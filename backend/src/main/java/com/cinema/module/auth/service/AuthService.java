package com.cinema.module.auth.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.util.JwtUtil;
import com.cinema.common.util.PasswordUtil;
import com.cinema.module.auth.dto.LoginDTO;
import com.cinema.module.auth.dto.RegisterDTO;
import com.cinema.module.auth.vo.LoginVO;
import com.cinema.module.user.entity.User;
import com.cinema.module.user.mapper.UserMapper;
import com.cinema.module.user.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.UUID;

/**
 * 认证业务：注册、登录、查询当前用户。
 */
@Service
@RequiredArgsConstructor
public class AuthService {

    /** 新用户默认普通会员（等级 1） */
    private static final long DEFAULT_LEVEL_ID = 1L;

    private final UserMapper userMapper;
    private final PasswordUtil passwordUtil;
    private final JwtUtil jwtUtil;

    @Transactional(rollbackFor = Exception.class)
    public UserVO register(RegisterDTO dto) {
        if (userMapper.countByPhone(dto.getPhone()) > 0) {
            throw new BizException(ErrorCode.PHONE_EXISTS, "该手机号已注册");
        }

        User user = new User();
        // 业务编号依赖自增主键，插入前先放一个唯一占位值，
        // 用 UUID 片段而不是固定字符串，避免并发注册时撞上 user_no 唯一索引。
        user.setUserNo("P" + UUID.randomUUID().toString().replace("-", "").substring(0, 11));
        user.setPhone(dto.getPhone());
        user.setPassword(passwordUtil.encode(dto.getPassword()));
        user.setNickname(dto.getNickname());
        user.setGender(0);
        user.setMemberLevelId(DEFAULT_LEVEL_ID);
        user.setPoints(0);
        user.setTotalConsume(BigDecimal.ZERO);
        user.setStatus(1);
        userMapper.insert(user);

        userMapper.updateUserNo(user.getId(), String.format("U%010d", user.getId()));

        return userMapper.selectVOById(user.getId());
    }

    public LoginVO login(LoginDTO dto) {
        User user = userMapper.selectByPhone(dto.getPhone());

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
        UserVO vo = userMapper.selectVOById(user.getId());
        return new LoginVO(token, vo);
    }

    public UserVO currentUser(Long userId) {
        UserVO vo = userMapper.selectVOById(userId);
        if (vo == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED, "用户不存在");
        }
        return vo;
    }
}
