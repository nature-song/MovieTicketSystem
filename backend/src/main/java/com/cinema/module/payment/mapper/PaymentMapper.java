package com.cinema.module.payment.mapper;

import com.cinema.module.payment.entity.Payment;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface PaymentMapper {

    int insert(Payment payment);
}
