package com.cinema.module.user.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.storage.FileStorageService;
import com.cinema.common.util.PasswordUtil;
import com.cinema.module.user.dto.PasswordChangeDTO;
import com.cinema.module.user.dto.ProfileUpdateDTO;
import com.cinema.module.user.mapper.UserMapper;
import com.cinema.module.user.vo.UserProfileVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.util.regex.Pattern;

/**
 * 个人资料维护。
 *
 * 手机号变更需要二次验证，本期未开放，因此修改资料只覆盖昵称、头像、性别、生日、邮箱。
 */
@Service
@RequiredArgsConstructor
public class UserProfileService {

    private static final Pattern EMAIL = Pattern.compile("^[\\w.+-]+@[\\w-]+(\\.[\\w-]+)+$");

    private final UserMapper userMapper;
    private final PasswordUtil passwordUtil;
    private final FileStorageService fileStorageService;

    public UserProfileVO get(Long userId) {
        UserProfileVO vo = userMapper.selectProfile(userId);
        if (vo == null) {
            throw new BizException(ErrorCode.ACCOUNT_NOT_FOUND, "用户不存在");
        }
        return vo;
    }

    @Transactional(rollbackFor = Exception.class)
    public UserProfileVO update(Long userId, ProfileUpdateDTO dto) {
        get(userId);

        LocalDate birthday = dto.getBirthday();
        if (birthday != null && birthday.isAfter(LocalDate.now())) {
            throw new BizException(ErrorCode.PARAM_INVALID, "生日不能晚于今天");
        }

        String email = trimToNull(dto.getEmail());
        if (email != null && !EMAIL.matcher(email).matches()) {
            throw new BizException(ErrorCode.PARAM_INVALID, "邮箱格式不正确");
        }

        String avatar = trimToNull(dto.getAvatar());
        String nickname = dto.getNickname().trim();

        userMapper.updateProfile(userId, nickname, avatar, dto.getGender(), birthday, email);
        return userMapper.selectProfile(userId);
    }

    /**
     * 上传并更新头像。旧头像文件不删除，避免误删仍被缓存引用的图片。
     */
    @Transactional(rollbackFor = Exception.class)
    public UserProfileVO updateAvatar(Long userId, org.springframework.web.multipart.MultipartFile file) {
        get(userId);
        String url = fileStorageService.saveAvatar(file);
        userMapper.updateAvatar(userId, url);
        return userMapper.selectProfile(userId);
    }

    @Transactional(rollbackFor = Exception.class)
    public void changePassword(Long userId, PasswordChangeDTO dto) {
        String encoded = userMapper.selectPasswordById(userId);
        if (encoded == null) {
            throw new BizException(ErrorCode.ACCOUNT_NOT_FOUND, "用户不存在");
        }
        if (!passwordUtil.matches(dto.getOldPassword(), encoded)) {
            throw new BizException(ErrorCode.PARAM_INVALID, "原密码不正确");
        }
        if (dto.getOldPassword().equals(dto.getNewPassword())) {
            throw new BizException(ErrorCode.PARAM_INVALID, "新密码不能与原密码相同");
        }
        userMapper.updatePassword(userId, passwordUtil.encode(dto.getNewPassword()));
    }

    private String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
