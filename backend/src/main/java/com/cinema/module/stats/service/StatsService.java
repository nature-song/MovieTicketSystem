package com.cinema.module.stats.service;

import com.cinema.common.admin.AdminContext;
import com.cinema.module.stats.mapper.StatsMapper;
import com.cinema.module.stats.vo.StatsOverviewVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

/**
 * 统计查询。影院范围从管理员上下文取，不接受前端传参。
 */
@Service
@RequiredArgsConstructor
public class StatsService {

    private final StatsMapper statsMapper;

    public StatsOverviewVO overview() {
        return statsMapper.selectOverview(AdminContext.cinemaId());
    }
}
