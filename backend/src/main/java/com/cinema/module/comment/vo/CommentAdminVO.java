package com.cinema.module.comment.vo;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class CommentAdminVO {
    private Long id;
    private Long userId;
    private String userNickname;
    private Long movieId;
    private String movieTitle;
    private Integer score;
    private String content;
    private Integer likeCount;
    /** 0 待审核 / 1 已通过 / 2 已拒绝 */
    private Integer status;
    private LocalDateTime createdAt;
}
