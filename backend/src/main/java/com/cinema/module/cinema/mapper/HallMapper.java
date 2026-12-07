package com.cinema.module.cinema.mapper;

import com.cinema.module.cinema.entity.Hall;
import com.cinema.module.cinema.vo.HallVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface HallMapper {

    List<HallVO> selectList(@Param("cinemaId") Long cinemaId);

    HallVO selectVOById(@Param("id") Long id);

    Hall selectById(@Param("id") Long id);

    long countByCinema(@Param("cinemaId") Long cinemaId);

    int insert(Hall hall);

    int updateBasic(Hall hall);

    int updateStatus(@Param("id") Long id, @Param("status") Integer status);

    long countSchedules(@Param("hallId") Long hallId);
}
