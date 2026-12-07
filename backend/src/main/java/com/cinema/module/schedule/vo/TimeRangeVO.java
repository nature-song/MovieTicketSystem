package com.cinema.module.schedule.vo;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class TimeRangeVO {
    private LocalDateTime start;
    private LocalDateTime end;
}
