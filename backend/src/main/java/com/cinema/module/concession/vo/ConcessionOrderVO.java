package com.cinema.module.concession.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;

@Data
public class ConcessionOrderVO {
    private Long id;
    private String orderNo;
    private Long userId;
    private String userPhone;
    private Long cinemaId;
    private String cinemaName;
    private BigDecimal totalAmount;
    private String pickupCode;
    private Integer status;
    private LocalDateTime payTime;
    private LocalDateTime createdAt;
    private List<ConcessionItemVO> items;
}
