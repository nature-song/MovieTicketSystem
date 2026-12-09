package com.cinema.module.comment.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.comment.dto.CommentCreateDTO;
import com.cinema.module.comment.mapper.CommentMapper;
import com.cinema.module.comment.vo.CommentEligibilityVO;
import com.cinema.module.comment.vo.CommentVO;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

/**
 * 影片评价。
 *
 * 规则 R-10：仅已观影用户可评价，每人每部影片限一条。
 * 本实现以「该影片存在已支付或已完成的订单」判定观影资格，
 * 未强制要求等到开场之后，便于演示；每人每片一条由 uk_user_movie 唯一索引兜底。
 *
 * 评论提交后直接展示并计入影片评分（已购票即可评价，无需人工审核）；
 * 评分重算由数据库触发器完成，管理端保留对违规评论的屏蔽能力。
 */
@Service
@RequiredArgsConstructor
public class CommentService {

    private final CommentMapper commentMapper;

    /** 公开评论列表，仅返回审核通过的评价 */
    public List<CommentVO> listByMovie(Long movieId) {
        return commentMapper.selectPublicByMovie(movieId);
    }

    public CommentEligibilityVO eligibility(Long userId, Long movieId) {
        CommentEligibilityVO vo = new CommentEligibilityVO();
        CommentVO mine = commentMapper.selectByUserAndMovie(userId, movieId);
        if (mine != null) {
            vo.setCanReview(false);
            vo.setReason(mine.getStatus() != null && mine.getStatus() == 0
                    ? "评价已提交，等待审核"
                    : "你已经评价过这部影片");
            vo.setMyComment(mine);
            return vo;
        }
        Long orderId = commentMapper.selectReviewableOrder(userId, movieId);
        if (orderId == null) {
            vo.setCanReview(false);
            vo.setReason("购买并支付该影片的影票后即可评价");
            return vo;
        }
        vo.setCanReview(true);
        return vo;
    }

    @Transactional(rollbackFor = Exception.class)
    public CommentVO create(Long userId, CommentCreateDTO dto) {
        if (commentMapper.selectMovieExists(dto.getMovieId()) == 0) {
            throw new BizException(ErrorCode.MOVIE_NOT_FOUND, "影片不存在");
        }
        Long orderId = commentMapper.selectReviewableOrder(userId, dto.getMovieId());
        if (orderId == null) {
            throw new BizException(ErrorCode.PARAM_INVALID, "购买并支付该影片的影票后才能评价");
        }
        if (commentMapper.selectByUserAndMovie(userId, dto.getMovieId()) != null) {
            throw new BizException(ErrorCode.PARAM_INVALID, "你已经评价过这部影片");
        }

        try {
            commentMapper.insertComment(userId, dto.getMovieId(), orderId,
                    dto.getScore(), dto.getContent().trim());
        } catch (DuplicateKeyException e) {
            throw new BizException(ErrorCode.PARAM_INVALID, "你已经评价过这部影片");
        }
        return commentMapper.selectByUserAndMovie(userId, dto.getMovieId());
    }
}
