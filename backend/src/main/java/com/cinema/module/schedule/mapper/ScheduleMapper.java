package com.cinema.module.schedule.mapper;

import com.cinema.module.schedule.vo.ScheduleVO;
import com.cinema.module.schedule.vo.SeatVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.time.LocalDate;
import java.util.List;

@Mapper
public interface ScheduleMapper {

    /** 某影片某天的可售场次 */
    List<ScheduleVO> selectByMovie(@Param("movieId") Long movieId,
                                   @Param("date") LocalDate date);

    ScheduleVO selectById(@Param("id") Long id);

    /** 场次对应影厅的全部座位及其占用状态 */
    List<SeatVO> selectSeatMap(@Param("scheduleId") Long scheduleId);

    /** 按座位 ID 批量查询占用状态 */
    List<SeatVO> selectSeatsByIds(@Param("scheduleId") Long scheduleId,
                                  @Param("seatIds") List<Long> seatIds);
}
