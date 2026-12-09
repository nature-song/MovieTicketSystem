package com.cinema.module.cinema.mapper;

import com.cinema.module.cinema.entity.Seat;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface SeatMapper {

    long countByHall(@Param("hallId") Long hallId);

    List<Seat> selectByHall(@Param("hallId") Long hallId);

    int insertBatch(@Param("seats") List<Seat> seats);

    int deleteByHall(@Param("hallId") Long hallId);
    /* ---------------- 管理端 ---------------- */

    com.cinema.module.cinema.vo.AdminSeatVO selectAdminById(@Param("id") Long id);

    java.util.List<com.cinema.module.cinema.vo.AdminSeatVO> selectAdminByHall(@Param("hallId") Long hallId);

    int updateSeat(@Param("id") Long id,
                   @Param("seatType") Integer seatType,
                   @Param("status") Integer status);

    /** 该座位是否存在有效占用（待支付/已支付/退款中订单） */
    long countActiveHold(@Param("seatId") Long seatId);
}
