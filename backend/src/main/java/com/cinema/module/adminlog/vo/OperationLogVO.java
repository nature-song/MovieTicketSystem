package com.cinema.module.adminlog.vo;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class OperationLogVO {
    private Long id;
    private Long adminId;
    private String adminName;
    private String opType;
    private String target;
    private String content;
    private String ip;
    private LocalDateTime createdAt;
}
