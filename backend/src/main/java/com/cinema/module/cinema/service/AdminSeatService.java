package com.cinema.module.cinema.service;

import com.cinema.common.admin.AdminGuard;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.cinema.dto.SeatUpdateDTO;
import com.cinema.module.cinema.entity.Hall;
import com.cinema.module.cinema.vo.AdminSeatVO;
import com.cinema.module.cinema.mapper.HallMapper;
import com.cinema.module.cinema.mapper.SeatMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * 管理端座位维护。
 *
 * 座位布局在创建影厅时一次性生成，这里只允许调整单个座位的类型与启停，
 * 不允许增删座位，避免已售座位错位。
 */
@Service
@RequiredArgsConstructor
public class AdminSeatService {

    private final SeatMapper seatMapper;
    private final HallMapper hallMapper;

    public AdminSeatVO detail(Long id) {
        AdminSeatVO seat = requireSeat(id);
        AdminGuard.requireCinemaAccess(requireHall(seat.getHallId()).getCinemaId());
        return seat;
    }

    @Transactional(rollbackFor = Exception.class)
    public AdminSeatVO update(Long id, SeatUpdateDTO dto) {
        AdminSeatVO seat = requireSeat(id);
        Hall hall = requireHall(seat.getHallId());
        AdminGuard.requireCinemaAccess(hall.getCinemaId());

        // 停用座位前确认没有效订单占用，否则观众已买的座位会被隐藏
        if (dto.getStatus() == 0 && seatMapper.countActiveHold(id) > 0) {
            throw new BizException(ErrorCode.SEAT_OCCUPIED,
                    "该座位已有有效订单占用，不能停用");
        }

        seatMapper.updateSeat(id, dto.getSeatType(), dto.getStatus());
        return seatMapper.selectAdminById(id);
    }

    /** 影厅完整座位布局，供管理端编辑 */
    public java.util.List<AdminSeatVO> layout(Long hallId) {
        Hall hall = requireHall(hallId);
        AdminGuard.requireCinemaAccess(hall.getCinemaId());
        return seatMapper.selectAdminByHall(hallId);
    }

    private AdminSeatVO requireSeat(Long id) {
        AdminSeatVO seat = seatMapper.selectAdminById(id);
        if (seat == null) {
            throw new BizException(ErrorCode.SEAT_NOT_FOUND, "座位不存在");
        }
        return seat;
    }

    private Hall requireHall(Long hallId) {
        Hall hall = hallMapper.selectById(hallId);
        if (hall == null) {
            throw new BizException(ErrorCode.HALL_NOT_FOUND, "影厅不存在");
        }
        return hall;
    }
}
