package com.cinema.module.adminauth.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.util.JwtUtil;
import com.cinema.common.util.PasswordUtil;
import com.cinema.module.adminauth.dto.AdminLoginDTO;
import com.cinema.module.adminauth.entity.Admin;
import com.cinema.module.adminauth.mapper.AdminMapper;
import com.cinema.module.adminauth.vo.AdminLoginVO;
import com.cinema.module.adminauth.vo.AdminVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * 管理员认证。与用户端完全独立，令牌载荷带管理角色与所属影院。
 */
@Service
@RequiredArgsConstructor
public class AdminAuthService {

    private final AdminMapper adminMapper;
    private final PasswordUtil passwordUtil;
    private final JwtUtil jwtUtil;

    @Transactional(rollbackFor = Exception.class)
    public AdminLoginVO login(AdminLoginDTO dto) {
        Admin admin = adminMapper.selectByUsername(dto.getUsername());
        if (admin == null || !passwordUtil.matches(dto.getPassword(), admin.getPassword())) {
            throw new BizException(ErrorCode.ADMIN_LOGIN_FAILED, "账号或密码错误");
        }
        if (admin.getStatus() != null && admin.getStatus() == 0) {
            throw new BizException(ErrorCode.ADMIN_DISABLED, "该管理员账号已停用");
        }

        adminMapper.updateLastLogin(admin.getId());
        String token = jwtUtil.signAdmin(admin.getId(), admin.getCinemaId(), admin.getRole());
        AdminVO vo = adminMapper.selectVOById(admin.getId());
        return new AdminLoginVO(token, vo);
    }

    /* ---------------- 管理员账号管理 ---------------- */

    public java.util.List<AdminVO> list() {
        return adminMapper.selectList();
    }

    @Transactional(rollbackFor = Exception.class)
    public AdminVO create(com.cinema.module.adminauth.dto.AdminSaveDTO dto) {
        if (adminMapper.countByUsername(dto.getUsername()) > 0) {
            throw new BizException(ErrorCode.PARAM_INVALID, "该账号已存在");
        }
        if (dto.getRole() == 1 && dto.getCinemaId() == null) {
            throw new BizException(ErrorCode.PARAM_INVALID, "影院管理员必须指定所属影院");
        }

        Admin admin = new Admin();
        admin.setUsername(dto.getUsername());
        admin.setPassword(passwordUtil.encode(dto.getPassword()));
        admin.setRealName(dto.getRealName());
        admin.setRole(dto.getRole());
        admin.setCinemaId(dto.getRole() == 2 ? null : dto.getCinemaId());
        admin.setStatus(1);
        adminMapper.insert(admin);
        return adminMapper.selectVOById(admin.getId());
    }

    @Transactional(rollbackFor = Exception.class)
    public void updateStatus(Long id, Integer status) {
        if (status == null || (status != 0 && status != 1)) {
            throw new BizException(ErrorCode.PARAM_INVALID, "管理员状态不正确");
        }
        if (adminMapper.selectVOById(id) == null) {
            throw new BizException(ErrorCode.ADMIN_LOGIN_FAILED, "管理员不存在");
        }
        adminMapper.updateStatus(id, status);
    }

    @Transactional(rollbackFor = Exception.class)
    public void resetPassword(Long id, String password) {
        if (adminMapper.selectVOById(id) == null) {
            throw new BizException(ErrorCode.ADMIN_LOGIN_FAILED, "管理员不存在");
        }
        adminMapper.updatePassword(id, passwordUtil.encode(password));
    }

    public AdminVO currentAdmin(Long adminId) {
        AdminVO vo = adminMapper.selectVOById(adminId);
        if (vo == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED, "管理员不存在");
        }
        return vo;
    }
}
