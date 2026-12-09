package com.cinema.module.cinema.service;

import com.cinema.common.admin.AdminContext;
import com.cinema.common.admin.AdminGuard;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.cinema.dto.CinemaSaveDTO;
import com.cinema.module.cinema.entity.Cinema;
import com.cinema.module.cinema.mapper.CinemaMapper;
import com.cinema.module.cinema.vo.CinemaVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalTime;
import java.util.List;

/**
 * 影院管理。超级管理员可新增与启停，影院管理员只能维护本店信息。
 */
@Service
@RequiredArgsConstructor
public class CinemaService {

    private static final LocalTime DEFAULT_OPEN = LocalTime.of(9, 0);
    private static final LocalTime DEFAULT_CLOSE = LocalTime.of(23, 59);

    private final CinemaMapper cinemaMapper;

    public List<CinemaVO> list() {
        // 影院管理员只能看到自己那一家
        return cinemaMapper.selectList(AdminContext.cinemaId());
    }

    /**
     * 按 ID 取影院，供其他模块校验营业时间等使用。
     */
    public CinemaVO get(Long id) {
        CinemaVO vo = cinemaMapper.selectVOById(id);
        if (vo == null) {
            throw new BizException(ErrorCode.CINEMA_NOT_FOUND, "影院不存在");
        }
        return vo;
    }

    /**
     * 观众端可见的影院，仅营业中的。
     */
    /** 营业中的影院列表，可按城市过滤 */
    public List<CinemaVO> listOpen(String city) {
        String filter = city == null || city.isBlank() ? null : city.trim();
        return cinemaMapper.selectOpen(filter);
    }

    /** 营业中影院覆盖的城市列表，供城市选择器使用 */
    public List<String> cities() {
        return cinemaMapper.selectCities();
    }

    @Transactional(rollbackFor = Exception.class)
    public CinemaVO create(CinemaSaveDTO dto) {
        AdminGuard.requireSuperAdmin();
        if (cinemaMapper.countByName(dto.getName()) > 0) {
            throw new BizException(ErrorCode.PARAM_INVALID, "已存在同名影院");
        }

        Cinema cinema = new Cinema();
        cinema.setCinemaNo(nextCinemaNo());
        applySave(cinema, dto);
        cinema.setStatus(1);
        cinemaMapper.insert(cinema);
        return cinemaMapper.selectVOById(cinema.getId());
    }

    @Transactional(rollbackFor = Exception.class)
    public CinemaVO update(Long id, CinemaSaveDTO dto) {
        Cinema cinema = cinemaMapper.selectById(id);
        if (cinema == null) {
            throw new BizException(ErrorCode.CINEMA_NOT_FOUND, "影院不存在");
        }
        AdminGuard.requireCinemaAccess(id);

        applySave(cinema, dto);
        cinemaMapper.update(cinema);
        return cinemaMapper.selectVOById(id);
    }

    @Transactional(rollbackFor = Exception.class)
    public void updateStatus(Long id, Integer status) {
        AdminGuard.requireSuperAdmin();
        Cinema cinema = cinemaMapper.selectById(id);
        if (cinema == null) {
            throw new BizException(ErrorCode.CINEMA_NOT_FOUND, "影院不存在");
        }
        if (status == 0 && cinemaMapper.countOpenSchedules(id) > 0) {
            throw new BizException(ErrorCode.CINEMA_IN_USE, "该影院还有未结束的场次，请先下线排片");
        }
        cinemaMapper.updateStatus(id, status);
    }

    private void applySave(Cinema cinema, CinemaSaveDTO dto) {
        cinema.setName(dto.getName());
        cinema.setCity(dto.getCity());
        cinema.setAddress(dto.getAddress());
        cinema.setPhone(dto.getPhone());
        cinema.setOpenTime(dto.getOpenTime() == null ? DEFAULT_OPEN : dto.getOpenTime());
        cinema.setCloseTime(dto.getCloseTime() == null ? DEFAULT_CLOSE : dto.getCloseTime());
        cinema.setIntro(dto.getIntro());
    }

    /** 影院编号按现有最大值递增，如 C004 */
    private String nextCinemaNo() {
        String max = cinemaMapper.selectMaxCinemaNo();
        int next = 1;
        if (max != null && max.length() > 1) {
            try {
                next = Integer.parseInt(max.substring(1)) + 1;
            } catch (NumberFormatException ignored) {
                next = 1;
            }
        }
        return String.format("C%03d", next);
    }
}
