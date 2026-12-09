package com.cinema.module.stats.mapper;

import com.cinema.module.stats.vo.DailyBoxOfficeVO;
import com.cinema.module.stats.vo.MovieBoxOfficeVO;
import com.cinema.module.stats.vo.StatsOverviewVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface StatsMapper {

    /** 按影院范围汇总今日与本月票房，cinemaId 为空表示全部 */
    StatsOverviewVO selectOverview(@Param("cinemaId") Long cinemaId);

    /** 最近 N 天的每日票房 */
    List<DailyBoxOfficeVO> selectDailyBoxOffice(@Param("cinemaId") Long cinemaId,
                                                @Param("days") int days);

    /** 最近 N 天的影片票房排行 */
    List<MovieBoxOfficeVO> selectMovieBoxOffice(@Param("cinemaId") Long cinemaId,
                                                @Param("days") int days);
    /** 上座率最高的场次 */
    List<com.cinema.module.stats.vo.AttendanceVO> selectAttendanceTop(@Param("cinemaId") Long cinemaId,
                                                                    @Param("days") int days,
                                                                    @Param("limit") int limit);

    /** 区间场次数与平均上座率 */
    com.cinema.module.stats.vo.AttendanceSummaryVO selectAttendanceSummary(@Param("cinemaId") Long cinemaId,
                                                                         @Param("days") int days);
}
