package com.cinema.module.member.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.member.mapper.MemberLevelMapper;
import com.cinema.module.member.vo.MemberLevelVO;
import com.cinema.module.member.vo.MemberProgressVO;
import com.cinema.module.user.service.UserService;
import com.cinema.module.user.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;

/**
 * 会员成长体系。
 *
 * 升级依据是「累计消费金额」（t_member_level.min_consume），
 * 由充值/支付时更新 total_consume 的触发器自行维护，这里只做读取与进度计算。
 */
@Service
@RequiredArgsConstructor
public class MemberService {

    private final MemberLevelMapper memberLevelMapper;
    private final UserService userService;

    public List<MemberLevelVO> listLevels() {
        return memberLevelMapper.selectAll();
    }

    public MemberProgressVO progress(Long userId) {
        UserVO user = userService.getById(userId);
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED, "用户不存在");
        }

        List<MemberLevelVO> levels = memberLevelMapper.selectAll();
        if (levels.isEmpty()) {
            throw new BizException(ErrorCode.SYSTEM_ERROR, "会员等级未配置");
        }

        BigDecimal consume = user.getTotalConsume() == null ? BigDecimal.ZERO : user.getTotalConsume();

        MemberLevelVO current = findCurrent(levels, user.getMemberLevelId(), consume);
        MemberLevelVO next = findNext(levels, current);

        MemberProgressVO vo = new MemberProgressVO();
        vo.setCurrentLevel(current);
        vo.setNextLevel(next);
        vo.setTotalConsume(consume);
        vo.setCurrentThreshold(current.getMinConsume());

        if (next == null) {
            // 已满级
            vo.setNextThreshold(null);
            vo.setRemainingAmount(BigDecimal.ZERO);
            vo.setProgress(1.0);
            return vo;
        }

        BigDecimal span = next.getMinConsume().subtract(current.getMinConsume());
        BigDecimal done = consume.subtract(current.getMinConsume());
        double ratio = span.compareTo(BigDecimal.ZERO) <= 0
                ? 1.0
                : done.divide(span, 4, RoundingMode.HALF_UP).doubleValue();
        vo.setNextThreshold(next.getMinConsume());
        vo.setProgress(Math.max(0.0, Math.min(1.0, ratio)));
        vo.setRemainingAmount(next.getMinConsume().subtract(consume).max(BigDecimal.ZERO));
        return vo;
    }

    private MemberLevelVO findCurrent(List<MemberLevelVO> levels, Long levelId, BigDecimal consume) {
        for (MemberLevelVO level : levels) {
            if (level.getId().equals(levelId)) {
                return level;
            }
        }
        // 等级字段异常时按累计消费兜底
        MemberLevelVO matched = levels.get(0);
        for (MemberLevelVO level : levels) {
            if (consume.compareTo(level.getMinConsume()) >= 0) {
                matched = level;
            }
        }
        return matched;
    }

    private MemberLevelVO findNext(List<MemberLevelVO> levels, MemberLevelVO current) {
        for (MemberLevelVO level : levels) {
            if (level.getMinConsume().compareTo(current.getMinConsume()) > 0) {
                return level;
            }
        }
        return null;
    }
}
