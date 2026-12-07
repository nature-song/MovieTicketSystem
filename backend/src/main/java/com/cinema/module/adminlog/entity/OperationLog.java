package com.cinema.module.adminlog.entity;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class OperationLog {
    private Long id;
    private Long adminId;
    private String opType;
    private String target;
    private String content;
    private String ip;
    private LocalDateTime createdAt;
}
