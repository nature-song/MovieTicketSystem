package com.cinema.module.cinema.service;

import com.cinema.common.admin.AdminContext;
import com.cinema.common.admin.AdminGuard;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.cinema.dto.HallSaveDTO;
import com.cinema.module.cinema.entity.Hall;
import com.cinema.module.cinema.entity.Seat;
import com.cinema.module.cinema.mapper.HallMapper;
import com.cinema.module.cinema.mapper.SeatMapper;
import com.cinema.module.cinema.vo.HallVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * 影厅管理。新建影厅时同步生成座位，座位行列为一次性设定，之后不再修改，
 * 避免已有场次与订单的座位数据错位。
 */
@Service
@RequiredArgsConstructor
public class HallService {

    private final HallMapper hallMapper;
    private final SeatMapper seatMapper;

    public List<HallVO> list(Long cinemaId) {
        return hallMapper.selectList(AdminGuard.scopeCinemaId(cinemaId));
    }

    public List<Seat> seats(Long hallId) {
        Hall hall = requireHall(hallId);
        AdminGuard.requireCinemaAccess(hall.getCinemaId());
        return seatMapper.selectByHall(hallId);
    }

    @Transactional(rollbackFor = Exception.class)
    public HallVO create(HallSaveDTO dto) {
        Long cinemaId = AdminContext.isSuperAdmin() ? dto.getCinemaId() : AdminContext.cinemaId();
        if (cinemaId == null) {
            throw new BizException(ErrorCode.PARAM_INVALID, "请选择所属影院");
        }
        AdminGuard.requireCinemaAccess(cinemaId);

        long existing = hallMapper.countByCinema(cinemaId);
        Hall hall = new Hall();
        hall.setCinemaId(cinemaId);
        hall.setHallNo(String.format("H%02d", existing + 1));
        hall.setName(dto.getName());
        hall.setHallType(dto.getHallType());
        hall.setRowCount(dto.getRowCount());
        hall.setColCount(dto.getColCount());
        hall.setSeatCount(dto.getRowCount() * dto.getColCount());
        hall.setStatus(1);
        hallMapper.insert(hall);

        seatMapper.insertBatch(buildSeats(hall, dto));
        return hallMapper.selectVOById(hall.getId());
    }

    @Transactional(rollbackFor = Exception.class)
    public HallVO update(Long id, HallSaveDTO dto) {
        Hall hall = requireHall(id);
        AdminGuard.requireCinemaAccess(hall.getCinemaId());

        hall.setName(dto.getName());
        hall.setHallType(dto.getHallType());
        hallMapper.updateBasic(hall);
        return hallMapper.selectVOById(id);
    }

    @Transactional(rollbackFor = Exception.class)
    public void updateStatus(Long id, Integer status) {
        Hall hall = requireHall(id);
        AdminGuard.requireCinemaAccess(hall.getCinemaId());
        if (status == 0 && hallMapper.countSchedules(id) > 0) {
            throw new BizException(ErrorCode.HALL_IN_USE, "该影厅还有未结束的场次，请先下线排片");
        }
        hallMapper.updateStatus(id, status);
    }

    /**
     * 按行列生成座位。情侣座与无障碍座按指定行号整排设置，其余为普通座。
     */
    private List<Seat> buildSeats(Hall hall, HallSaveDTO dto) {
        Set<Integer> couple = new HashSet<>(nullSafe(dto.getCoupleRows()));
        Set<Integer> accessible = new HashSet<>(nullSafe(dto.getAccessibleRows()));

        List<Seat> seats = new ArrayList<>(hall.getSeatCount());
        for (int row = 1; row <= hall.getRowCount(); row++) {
            int type = couple.contains(row) ? 1 : accessible.contains(row) ? 2 : 0;
            for (int col = 1; col <= hall.getColCount(); col++) {
                seats.add(new Seat(hall.getId(), row, col, type));
            }
        }
        return seats;
    }

    private List<Integer> nullSafe(List<Integer> value) {
        return value == null ? List.of() : value;
    }

    private Hall requireHall(Long id) {
        Hall hall = hallMapper.selectById(id);
        if (hall == null) {
            throw new BizException(ErrorCode.HALL_NOT_FOUND, "影厅不存在");
        }
        return hall;
    }
}
