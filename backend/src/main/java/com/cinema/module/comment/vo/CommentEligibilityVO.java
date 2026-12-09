package com.cinema.module.comment.vo;

import lombok.Data;

/**
 * 当前用户对某部影片的评价资格。
 */
@Data
public class CommentEligibilityVO {
    /** 是否可发表 */
    private Boolean canReview;
    /** 不可发表的原因，可发表时为空 */
    private String reason;
    /** 已发表的评论，未发表为空 */
    private CommentVO myComment;
}
