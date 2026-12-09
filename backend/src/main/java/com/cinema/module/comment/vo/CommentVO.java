package com.cinema.module.comment.vo;

import lombok.Data;

import java.time.LocalDateTime;

/**
 * 影片评论（公开可见，仅已审核通过）。
 */
@Data
public class CommentVO {
    private Long id;
    private Long userId;
    private String userNickname;
    private String userAvatar;
    private Integer score;
    private String content;
    private Integer likeCount;
    /** 0 待审核 / 1 已通过 / 2 已拒绝，公开列表不返回 */
    private Integer status;
    private LocalDateTime createdAt;
}
