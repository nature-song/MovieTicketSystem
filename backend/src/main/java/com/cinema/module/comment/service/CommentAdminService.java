package com.cinema.module.comment.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.result.PageResult;
import com.cinema.module.comment.mapper.CommentMapper;
import com.cinema.module.comment.vo.CommentAdminVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

/**
 * 评论审核。状态变更后由数据库触发器重算影片评分与评论数。
 */
@Service
@RequiredArgsConstructor
public class CommentAdminService {

    private final CommentMapper commentMapper;

    public PageResult<CommentAdminVO> page(Integer status, Integer page, Integer size) {
        int p = page == null || page < 1 ? 1 : page;
        int s = size == null || size < 1 ? 10 : Math.min(size, 100);

        long total = commentMapper.countAdmin(status);
        if (total == 0) {
            return PageResult.of(0, p, s, List.of());
        }
        return PageResult.of(total, p, s, commentMapper.selectAdminPage(status, (p - 1) * s, s));
    }

    @Transactional(rollbackFor = Exception.class)
    public void updateStatus(Long id, Integer status) {
        if (status == null || status < 1 || status > 2) {
            throw new BizException(ErrorCode.PARAM_INVALID, "评论状态不正确");
        }
        if (commentMapper.selectById(id) == null) {
            throw new BizException(ErrorCode.PARAM_INVALID, "评论不存在");
        }
        commentMapper.updateStatus(id, status);
    }
}
