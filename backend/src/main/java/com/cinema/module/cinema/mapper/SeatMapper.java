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
}
