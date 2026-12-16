package com.cinema.module.schedule.mapper;

import com.cinema.module.schedule.vo.ScheduleVO;
import com.cinema.module.schedule.vo.SeatVO;
import com.cinema.module.schedule.vo.TimeRangeVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

@Mapper
public interface ScheduleMapper {

    /* ---------------- 用户端 ---------------- */

    /** 按影院 / 影片 / 日期查询可售场次，条件均可选 */
    List<ScheduleVO> selectByQuery(@Param("cinemaId") Long cinemaId,
                                   @Param("movieId") Long movieId,
                                   @Param("city") String city,
                                   @Param("date") LocalDate date);

    ScheduleVO selectById(@Param("id") Long id);

    /** 锁定场次行（SELECT ... FOR UPDATE），用于下单时串行化同场次的库存更新 */
    Long lockById(@Param("id") Long id);

    List<SeatVO> selectSeatMap(@Param("scheduleId") Long scheduleId);

    List<SeatVO> selectSeatsByIds(@Param("scheduleId") Long scheduleId,
                                  @Param("seatIds") List<Long> seatIds);

    /* ---------------- 管理端 ---------------- */

    List<ScheduleVO> selectAdminList(@Param("cinemaId") Long cinemaId,
                                     @Param("date") LocalDate date,
                                     @Param("movieId") Long movieId,
                                     @Param("hallId") Long hallId,
                                     @Param("status") Integer status);

    /** 同厅时间冲突计数，含前后各 15 分钟清场间隔（规则 R-03） */
    long countConflict(@Param("hallId") Long hallId,
                       @Param("startTime") LocalDateTime startTime,
                       @Param("endTime") LocalDateTime endTime);

    /** 某影厅某天已排场次的时间区间，用于空档查询与智能排片 */
    List<TimeRangeVO> selectOccupiedByHallAndDate(@Param("hallId") Long hallId,
                                                  @Param("date") LocalDate date);

    int insertSchedule(@Param("scheduleNo") String scheduleNo,
                       @Param("cinemaId") Long cinemaId,
                       @Param("hallId") Long hallId,
                       @Param("movieId") Long movieId,
                       @Param("showDate") LocalDate showDate,
                       @Param("startTime") LocalDateTime startTime,
                       @Param("endTime") LocalDateTime endTime,
                       @Param("showType") Integer showType,
                       @Param("langType") Integer langType,
                       @Param("basePrice") BigDecimal basePrice,
                       @Param("seatTotal") Integer seatTotal);

    Long selectIdByScheduleNo(@Param("scheduleNo") String scheduleNo);

    int updatePrice(@Param("id") Long id, @Param("basePrice") BigDecimal basePrice);

    int updateStatus(@Param("id") Long id, @Param("status") Integer status);

    /** 调用批量排片存储过程，返回参数写入 map */
    void callGenerateSchedules(Map<String, Object> params);
}
