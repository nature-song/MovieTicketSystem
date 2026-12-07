package com.cinema.module.schedule.service;

import com.cinema.common.admin.AdminGuard;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.cinema.entity.Hall;
import com.cinema.module.cinema.mapper.HallMapper;
import com.cinema.module.cinema.service.CinemaService;
import com.cinema.module.cinema.vo.CinemaVO;
import com.cinema.module.movie.service.MovieService;
import com.cinema.module.movie.vo.MovieVO;
import com.cinema.module.schedule.dto.ScheduleBatchDTO;
import com.cinema.module.schedule.dto.ScheduleSaveDTO;
import com.cinema.module.schedule.mapper.ScheduleMapper;
import com.cinema.module.schedule.vo.ScheduleBatchResultVO;
import com.cinema.module.schedule.vo.ScheduleVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 排片管理。
 *
 * 三条业务规则：
 * - R-03 同厅场次不重叠，间隔不少于 15 分钟：单条添加由 countConflict 校验，
 *   批量生成由存储过程 sp_generate_schedules 内部校验并整批回滚；
 * - R-04 影片仅可在上映日期至下映日期之间排片：本层校验；
 * - R-14 场次起止时间须落在影院营业时间内：本层校验。
 */
@Service
@RequiredArgsConstructor
public class AdminScheduleService {

    private static final DateTimeFormatter NO_TIME = DateTimeFormatter.ofPattern("yyyyMMddHHmm");

    private final ScheduleMapper scheduleMapper;
    private final HallMapper hallMapper;
    private final CinemaService cinemaService;
    private final MovieService movieService;

    public List<ScheduleVO> list(Long cinemaId, LocalDate date, Long movieId,
                                 Long hallId, Integer status) {
        List<ScheduleVO> list = scheduleMapper.selectAdminList(
                AdminGuard.scopeCinemaId(cinemaId), date, movieId, hallId, status);
        list.forEach(this::fillAvailable);
        return list;
    }

    /* ---------------- 单条添加 ---------------- */

    @Transactional(rollbackFor = Exception.class)
    public ScheduleVO create(ScheduleSaveDTO dto) {
        Hall hall = requireHall(dto.getHallId());
        AdminGuard.requireCinemaAccess(hall.getCinemaId());
        MovieVO movie = movieService.detail(dto.getMovieId());
        CinemaVO cinema = cinemaService.get(hall.getCinemaId());

        LocalDateTime start = LocalDateTime.of(dto.getShowDate(), dto.getStartTime());
        LocalDateTime end = start.plusMinutes(movie.getDuration());

        validatePeriod(movie, dto.getShowDate());
        validateBusinessHours(cinema, start, end);
        validateConflict(hall.getId(), start, end);

        String scheduleNo = "S" + start.format(NO_TIME) + String.format("%03d", hall.getId());
        scheduleMapper.insertSchedule(scheduleNo, cinema.getId(), hall.getId(), movie.getId(),
                dto.getShowDate(), start, end, dto.getShowType(), dto.getLangType(),
                dto.getBasePrice(), hall.getSeatCount());

        Long id = scheduleMapper.selectIdByScheduleNo(scheduleNo);
        ScheduleVO vo = scheduleMapper.selectById(id);
        fillAvailable(vo);
        return vo;
    }

    /* ---------------- 批量生成 ---------------- */

    @Transactional(rollbackFor = Exception.class)
    public ScheduleBatchResultVO batch(ScheduleBatchDTO dto) {
        Hall hall = requireHall(dto.getHallId());
        AdminGuard.requireCinemaAccess(hall.getCinemaId());
        MovieVO movie = movieService.detail(dto.getMovieId());
        CinemaVO cinema = cinemaService.get(hall.getCinemaId());

        if (dto.getStartDate().isAfter(dto.getEndDate())) {
            throw new BizException(ErrorCode.PARAM_INVALID, "结束日期不能早于起始日期");
        }
        validatePeriodRange(movie, dto.getStartDate(), dto.getEndDate());
        validateBatchHours(cinema, dto, movie.getDuration());

        Map<String, Object> params = new HashMap<>();
        params.put("cinemaId", hall.getCinemaId());
        params.put("hallId", hall.getId());
        params.put("movieId", movie.getId());
        params.put("startDate", dto.getStartDate());
        params.put("endDate", dto.getEndDate());
        params.put("firstStart", dto.getFirstStart());
        params.put("perDay", dto.getPerDay());
        params.put("intervalMin", dto.getIntervalMin());
        params.put("price", dto.getBasePrice());
        params.put("showType", dto.getShowType());
        params.put("langType", dto.getLangType());

        scheduleMapper.callGenerateSchedules(params);

        Integer code = (Integer) params.get("code");
        String msg = (String) params.get("msg");
        Integer created = (Integer) params.get("created");
        if (code == null || code != 200) {
            throw new BizException(mapProcedureCode(code), msg == null ? "批量排片失败" : msg);
        }
        return new ScheduleBatchResultVO(created == null ? 0 : created, msg);
    }

    /* ---------------- 改价与停售 ---------------- */

    @Transactional(rollbackFor = Exception.class)
    public ScheduleVO updatePrice(Long id, BigDecimal price) {
        ScheduleVO schedule = requireSchedule(id);
        AdminGuard.requireCinemaAccess(schedule.getCinemaId());
        if (price == null || price.compareTo(BigDecimal.ZERO) <= 0) {
            throw new BizException(ErrorCode.PARAM_INVALID, "票价必须大于 0");
        }
        scheduleMapper.updatePrice(id, price);
        ScheduleVO vo = scheduleMapper.selectById(id);
        fillAvailable(vo);
        return vo;
    }

    @Transactional(rollbackFor = Exception.class)
    public void updateStatus(Long id, Integer status) {
        ScheduleVO schedule = requireSchedule(id);
        AdminGuard.requireCinemaAccess(schedule.getCinemaId());
        if (status == null || (status != 0 && status != 1)) {
            throw new BizException(ErrorCode.PARAM_INVALID, "场次状态不正确");
        }
        scheduleMapper.updateStatus(id, status);
    }

    /* ---------------- 校验与工具 ---------------- */

    private void validatePeriod(MovieVO movie, LocalDate showDate) {
        if (showDate.isBefore(movie.getReleaseDate())) {
            throw new BizException(ErrorCode.MOVIE_NOT_IN_PERIOD, "影片尚未上映，不能排片");
        }
        if (movie.getOfflineDate() != null && showDate.isAfter(movie.getOfflineDate())) {
            throw new BizException(ErrorCode.MOVIE_NOT_IN_PERIOD, "影片已下映，不能排片");
        }
    }

    private void validatePeriodRange(MovieVO movie, LocalDate startDate, LocalDate endDate) {
        if (startDate.isBefore(movie.getReleaseDate()) && endDate.isBefore(movie.getReleaseDate())) {
            throw new BizException(ErrorCode.MOVIE_NOT_IN_PERIOD, "所选日期均早于影片上映日期");
        }
        if (movie.getOfflineDate() != null && startDate.isAfter(movie.getOfflineDate())) {
            throw new BizException(ErrorCode.MOVIE_NOT_IN_PERIOD, "所选日期均晚于影片下映日期");
        }
    }

    private void validateBusinessHours(CinemaVO cinema, LocalDateTime start, LocalDateTime end) {
        LocalTime open = cinema.getOpenTime();
        LocalTime close = cinema.getCloseTime();
        if (open != null && start.toLocalTime().isBefore(open)) {
            throw new BizException(ErrorCode.OUT_OF_BUSINESS_HOURS, "开场时间早于影院营业时间");
        }
        if (!end.toLocalDate().equals(start.toLocalDate())) {
            throw new BizException(ErrorCode.OUT_OF_BUSINESS_HOURS, "场次跨天，超出影院营业时间");
        }
        if (close != null && end.toLocalTime().isAfter(close)) {
            throw new BizException(ErrorCode.OUT_OF_BUSINESS_HOURS, "散场时间晚于影院营业时间");
        }
    }

    /**
     * 批量排片按 firstStart + j*(片长+间隔) 推进，这里只校验首场与末场是否在营业时间内。
     */
    private void validateBatchHours(CinemaVO cinema, ScheduleBatchDTO dto, int duration) {
        int step = duration + dto.getIntervalMin();
        LocalDateTime firstStart = LocalDateTime.of(dto.getStartDate(), dto.getFirstStart());
        LocalDateTime lastStart = firstStart.plusMinutes((long) step * (dto.getPerDay() - 1));
        LocalDateTime lastEnd = lastStart.plusMinutes(duration);
        validateBusinessHours(cinema, firstStart, lastEnd);
    }

    private void validateConflict(Long hallId, LocalDateTime start, LocalDateTime end) {
        if (scheduleMapper.countConflict(hallId, start, end) > 0) {
            throw new BizException(ErrorCode.SCHEDULE_CONFLICT,
                    "该影厅此时段已有场次，或间隔不足 15 分钟");
        }
    }

    private int mapProcedureCode(Integer code) {
        if (code == null) {
            return ErrorCode.SYSTEM_ERROR;
        }
        return switch (code) {
            case 404 -> ErrorCode.PARAM_INVALID;
            case 409 -> ErrorCode.SCHEDULE_CONFLICT;
            default -> ErrorCode.SYSTEM_ERROR;
        };
    }

    private Hall requireHall(Long hallId) {
        Hall hall = hallMapper.selectById(hallId);
        if (hall == null) {
            throw new BizException(ErrorCode.HALL_NOT_FOUND, "影厅不存在");
        }
        return hall;
    }

    private ScheduleVO requireSchedule(Long id) {
        ScheduleVO vo = scheduleMapper.selectById(id);
        if (vo == null) {
            throw new BizException(ErrorCode.SCHEDULE_NOT_FOUND, "场次不存在或已停售");
        }
        return vo;
    }

    private void fillAvailable(ScheduleVO vo) {
        int total = vo.getSeatTotal() == null ? 0 : vo.getSeatTotal();
        int sold = vo.getSeatSold() == null ? 0 : vo.getSeatSold();
        vo.setAvailableSeats(Math.max(total - sold, 0));
    }
}
