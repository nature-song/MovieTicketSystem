package com.cinema.module.stats.mapper;

import com.cinema.module.stats.vo.StatsOverviewVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

@Mapper
public interface StatsMapper {

    /** 按影院范围汇总今日与本月票房，cinemaId 为空表示全部 */
    StatsOverviewVO selectOverview(@Param("cinemaId") Long cinemaId);
}
