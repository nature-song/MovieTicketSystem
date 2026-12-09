package com.cinema.module.user.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.result.PageResult;
import com.cinema.module.user.mapper.UserMapper;
import com.cinema.module.user.vo.AdminUserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

/**
 * 管理端用户管理。用户数据属于全平台，不按影院隔离。
 */
@Service
@RequiredArgsConstructor
public class UserAdminService {

    private final UserMapper userMapper;

    public PageResult<AdminUserVO> page(String keyword, Integer page, Integer size) {
        int p = page == null || page < 1 ? 1 : page;
        int s = size == null || size < 1 ? 10 : Math.min(size, 100);
        String kw = keyword == null || keyword.isBlank() ? null : keyword.trim();

        long total = userMapper.countAdmin(kw);
        if (total == 0) {
            return PageResult.of(0, p, s, List.of());
        }
        return PageResult.of(total, p, s, userMapper.selectAdminPage(kw, (p - 1) * s, s));
    }

    @Transactional(rollbackFor = Exception.class)
    public void updateStatus(Long id, Integer status) {
        if (status == null || (status != 0 && status != 1)) {
            throw new BizException(ErrorCode.PARAM_INVALID, "用户状态不正确");
        }
        if (userMapper.selectVOById(id) == null) {
            throw new BizException(ErrorCode.ACCOUNT_NOT_FOUND, "用户不存在");
        }
        userMapper.updateStatus(id, status);
    }
}
