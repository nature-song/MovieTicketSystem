package com.cinema.module.user.service;

import com.cinema.common.exception.BizException;
import com.cinema.common.constant.ErrorCode;
import com.cinema.module.user.entity.User;
import com.cinema.module.user.mapper.UserMapper;
import com.cinema.module.user.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.UUID;

/**
 * 用户相关的统一入口。其他模块需要用户数据时调用这里，不要直接依赖 UserMapper。
 */
@Service
@RequiredArgsConstructor
public class UserService {

    /** 新用户默认普通会员（等级 1） */
    private static final long DEFAULT_LEVEL_ID = 1L;

    private final UserMapper userMapper;

    public User findByPhone(String phone) {
        return userMapper.selectByPhone(phone);
    }

    /**
     * 校验用户账号可用（未被冻结）。
     * 冻结后已签发的 JWT 仍可能有效，因此下单、支付等关键动作必须再查一次库。
     */
    public void assertActive(Long id) {
        UserVO vo = getById(id);
        if (vo == null) {
            throw new BizException(ErrorCode.ACCOUNT_NOT_FOUND, "用户不存在");
        }
        if (vo.getStatus() != null && vo.getStatus() == 0) {
            throw new BizException(ErrorCode.ACCOUNT_DISABLED, "账号已被冻结，请联系影院");
        }
    }

    public UserVO getById(Long id) {
        return userMapper.selectVOById(id);
    }

    public boolean phoneExists(String phone) {
        return userMapper.countByPhone(phone) > 0;
    }

    /**
     * 创建用户。密码由调用方加密后传入，避免用户模块依赖认证逻辑。
     */
    @Transactional(rollbackFor = Exception.class)
    public UserVO create(String phone, String encodedPassword, String nickname) {
        User user = new User();
        // 业务编号依赖自增主键，先放一个唯一占位值，
        // 用 UUID 片段而不是固定字符串，避免并发注册时撞上 user_no 唯一索引。
        user.setUserNo("P" + UUID.randomUUID().toString().replace("-", "").substring(0, 11));
        user.setPhone(phone);
        user.setPassword(encodedPassword);
        user.setNickname(nickname);
        user.setGender(0);
        user.setMemberLevelId(DEFAULT_LEVEL_ID);
        user.setPoints(0);
        user.setTotalConsume(BigDecimal.ZERO);
        user.setStatus(1);
        userMapper.insert(user);

        userMapper.updateUserNo(user.getId(), String.format("U%010d", user.getId()));
        return userMapper.selectVOById(user.getId());
    }
}
