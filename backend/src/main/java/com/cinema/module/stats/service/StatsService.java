package com.cinema.module.stats.service;

import com.cinema.common.admin.AdminContext;
import com.cinema.module.stats.mapper.StatsMapper;
import com.cinema.module.stats.vo.DailyBoxOfficeVO;
import com.cinema.module.stats.vo.MovieBoxOfficeVO;
import com.cinema.module.stats.vo.StatsOverviewVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;

/**
 * 统计查询。影院范围从管理员上下文取，不接受前端传参。
 * 数据来自数据库视图，应用层只做参数归一化。
 */
@Service
@RequiredArgsConstructor
public class StatsService {

    private static final int DEFAULT_DAYS = 30;
    private static final int MAX_DAYS = 365;

    private final StatsMapper statsMapper;

    public StatsOverviewVO overview() {
        return statsMapper.selectOverview(AdminContext.cinemaId());
    }

    public List<DailyBoxOfficeVO> dailyBoxOffice(Integer days) {
        return statsMapper.selectDailyBoxOffice(AdminContext.cinemaId(), normalizeDays(days));
    }

    public List<MovieBoxOfficeVO> movieBoxOffice(Integer days) {
        return statsMapper.selectMovieBoxOffice(AdminContext.cinemaId(), normalizeDays(days));
    }

    private int normalizeDays(Integer days) {
        if (days == null || days < 1) {
            return DEFAULT_DAYS;
        }
        return Math.min(days, MAX_DAYS);
    }
}
