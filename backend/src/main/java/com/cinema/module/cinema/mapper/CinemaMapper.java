package com.cinema.module.cinema.mapper;

import com.cinema.module.cinema.entity.Cinema;
import com.cinema.module.cinema.vo.CinemaVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface CinemaMapper {

    List<CinemaVO> selectList(@Param("cinemaId") Long cinemaId);

    /** 营业中的影院，可按城市过滤 */
    List<CinemaVO> selectOpen(@Param("city") String city);

    /** 营业中影院覆盖的城市列表 */
    List<String> selectCities();

    Cinema selectById(@Param("id") Long id);

    CinemaVO selectVOById(@Param("id") Long id);

    long countByName(@Param("name") String name);

    String selectMaxCinemaNo();

    int insert(Cinema cinema);

    int update(Cinema cinema);

    int updateStatus(@Param("id") Long id, @Param("status") Integer status);

    long countOpenSchedules(@Param("cinemaId") Long cinemaId);
}
