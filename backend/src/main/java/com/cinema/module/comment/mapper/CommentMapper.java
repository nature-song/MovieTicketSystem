package com.cinema.module.comment.mapper;

import com.cinema.module.comment.vo.CommentAdminVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface CommentMapper {

    List<CommentAdminVO> selectAdminPage(@Param("status") Integer status,
                                         @Param("offset") int offset,
                                         @Param("size") int size);

    long countAdmin(@Param("status") Integer status);

    CommentAdminVO selectById(@Param("id") Long id);

    int updateStatus(@Param("id") Long id, @Param("status") Integer status);

    /* ---------------- 用户端 ---------------- */

    /** 影片下已通过审核的评论 */
    java.util.List<com.cinema.module.comment.vo.CommentVO> selectPublicByMovie(@Param("movieId") Long movieId);

    /** 当前用户对该影片的评论（含待审核） */
    com.cinema.module.comment.vo.CommentVO selectByUserAndMovie(@Param("userId") Long userId,
                                                                @Param("movieId") Long movieId);

    /** 用户在该影片下可用于评价的已支付/已完成订单，返回订单 ID，没有则返回空 */
    Long selectReviewableOrder(@Param("userId") Long userId, @Param("movieId") Long movieId);

    long selectMovieExists(@Param("movieId") Long movieId);

    int insertComment(@Param("userId") Long userId,
                      @Param("movieId") Long movieId,
                      @Param("orderId") Long orderId,
                      @Param("score") Integer score,
                      @Param("content") String content);
}
