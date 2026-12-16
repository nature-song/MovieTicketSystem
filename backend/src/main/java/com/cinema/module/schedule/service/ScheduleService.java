package com.cinema.module.schedule.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.schedule.dto.ScheduleQueryDTO;
import com.cinema.module.schedule.mapper.ScheduleMapper;
import com.cinema.module.schedule.vo.ScheduleVO;
import com.cinema.module.schedule.vo.SeatMapVO;
import com.cinema.module.schedule.vo.SeatVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.List;

/**
 * 场次与座位查询。选座下单在订单模块实现，这里只提供只读能力。
 */
@Service
@RequiredArgsConstructor
public class ScheduleService {

    private final ScheduleMapper scheduleMapper;

    /**
     * 场次查询，对应设计报告 B-04。
     * 影院、影片、日期三个条件均可选，未指定日期时默认查今天。
     */
    public List<ScheduleVO> listByQuery(ScheduleQueryDTO query) {
        LocalDate date = query.getDate() == null ? LocalDate.now() : query.getDate();
        List<ScheduleVO> list = scheduleMapper.selectByQuery(
                query.getCinemaId(), query.getMovieId(), query.getCity(), date);
        list.forEach(this::fillAvailable);
        return list;
    }

    /**
     * 下单前锁定场次行。同一场次的并发下单在这里排队，
     * 避免 t_order 外键的 S 锁与 seat_sold 触发器的 X 锁互相升级造成死锁。
     */
    public void lockForOrder(Long scheduleId) {
        scheduleMapper.lockById(scheduleId);
    }

    public ScheduleVO detail(Long id) {
        ScheduleVO vo = scheduleMapper.selectById(id);
        if (vo == null) {
            throw new BizException(ErrorCode.SCHEDULE_NOT_FOUND, "场次不存在或已停售");
        }
        fillAvailable(vo);
        return vo;
    }

    public SeatMapVO seatMap(Long scheduleId) {
        ScheduleVO schedule = detail(scheduleId);
        List<SeatVO> seats = scheduleMapper.selectSeatMap(scheduleId);
        SeatMapVO map = new SeatMapVO();
        map.setSchedule(schedule);
        map.setSeats(seats);
        return map;
    }

    /**
     * 按 ID 批量查询座位当前状态。供下单模块校验座位可用性使用。
     */
    public List<SeatVO> seatsByIds(Long scheduleId, List<Long> seatIds) {
        if (seatIds == null || seatIds.isEmpty()) {
            return List.of();
        }
        return scheduleMapper.selectSeatsByIds(scheduleId, seatIds);
    }

    private void fillAvailable(ScheduleVO vo) {
        int total = vo.getSeatTotal() == null ? 0 : vo.getSeatTotal();
        int sold = vo.getSeatSold() == null ? 0 : vo.getSeatSold();
        vo.setAvailableSeats(Math.max(total - sold, 0));
    }
}
