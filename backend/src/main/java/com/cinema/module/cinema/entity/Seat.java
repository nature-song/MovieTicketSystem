package com.cinema.module.cinema.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class Seat {
    private Long hallId;
    private Integer rowNo;
    private Integer colNo;
    private Integer seatType;
}
