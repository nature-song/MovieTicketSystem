package com.cinema.module.coupon.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.result.PageResult;
import com.cinema.module.coupon.dto.CouponSaveDTO;
import com.cinema.module.coupon.entity.Coupon;
import com.cinema.module.coupon.mapper.CouponMapper;
import com.cinema.module.coupon.vo.AdminCouponVO;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.List;

/**
 * 管理端优惠券模板管理。
 *
 * 业务规则参考主流票务后台的券管理：
 * 1. 券模板分三种：满减、折扣、立减；折扣券存折扣率（0.90 = 9 折），满减/立减存面额。
 * 2. 新建后可选立即上架或暂不上架；上架中的券才会出现在领券中心。
 * 3. 已经被用户领取过的券，不允许修改券类型、面额、门槛、适用范围与开始时间，
 *    避免已发出去的券权益被悄悄改变；只允许改名称、延长结束时间、追加发行量。
 * 4. 发行总量只能追加不能减少；剩余可领数量 = 发行总量 − 已领取数量，始终由服务端算。
 * 5. 下架不影响已领取的券继续使用；已过有效期的券不允许重新上架。
 * 6. 不做物理删除：按项目约定统一用「下架 / 停发」。
 */
@Service
@RequiredArgsConstructor
public class AdminCouponService {

    private final CouponMapper couponMapper;

    /* ================= 查询 ================= */

    public PageResult<AdminCouponVO> page(String keyword, Integer status, Integer page, Integer size) {
        int p = page == null || page < 1 ? 1 : page;
        int s = size == null || size < 1 ? 10 : Math.min(size, 100);
        String kw = keyword == null ? null : keyword.trim();
        if (kw != null && kw.isEmpty()) {
            kw = null;
        }

        long total = couponMapper.countAdmin(kw, status);
        if (total == 0) {
            return PageResult.of(0, p, s, List.of());
        }
        List<AdminCouponVO> records = couponMapper.selectAdminPage(kw, status, (p - 1) * s, s);
        records.forEach(this::fillState);
        return PageResult.of(total, p, s, records);
    }

    /* ================= 新建 ================= */

    @Transactional(rollbackFor = Exception.class)
    public AdminCouponVO create(CouponSaveDTO dto) {
        normalize(dto);
        validate(dto);

        Coupon coupon = new Coupon();
        applyFields(coupon, dto);
        coupon.setTotalQty(dto.getTotalQty());
        coupon.setRemainQty(dto.getTotalQty());
        coupon.setStatus(dto.getStatus() == null ? 1 : dto.getStatus());

        for (int attempt = 1; attempt <= 3; attempt++) {
            coupon.setCouponNo(nextCouponNo());
            try {
                couponMapper.insertCoupon(coupon);
                return load(coupon.getId());
            } catch (DuplicateKeyException e) {
                coupon.setId(null);
            }
        }
        throw new BizException(ErrorCode.SYSTEM_ERROR, "券编号生成失败，请重试");
    }

    /* ================= 编辑 ================= */

    @Transactional(rollbackFor = Exception.class)
    public AdminCouponVO update(Long id, CouponSaveDTO dto) {
        AdminCouponVO existing = couponMapper.selectAdminById(id);
        if (existing == null) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "优惠券不存在");
        }
        normalize(dto);
        validate(dto);

        int claimed = existing.getClaimedCount() == null ? 0 : existing.getClaimedCount();
        if (claimed > 0) {
            if (!sameRights(existing, dto)) {
                throw new BizException(ErrorCode.PARAM_INVALID,
                        "该券已有用户领取，券类型、面额、门槛、适用范围与开始时间不可修改");
            }
            if (dto.getValidEnd().isBefore(existing.getValidEnd())) {
                throw new BizException(ErrorCode.PARAM_INVALID,
                        "该券已有用户领取，有效期结束时间只能延长，不能缩短");
            }
            if (dto.getTotalQty() < existing.getTotalQty()) {
                throw new BizException(ErrorCode.PARAM_INVALID,
                        "该券已有用户领取，发行总量只能追加，不能减少");
            }
        }

        Coupon coupon = new Coupon();
        coupon.setId(id);
        applyFields(coupon, dto);
        coupon.setTotalQty(dto.getTotalQty());
        // 剩余可领数量始终等于 总量 − 已领取
        coupon.setRemainQty(Math.max(dto.getTotalQty() - claimed, 0));
        couponMapper.updateCoupon(coupon);
        return load(id);
    }

    /* ================= 上架 / 下架 ================= */

    @Transactional(rollbackFor = Exception.class)
    public void updateStatus(Long id, Integer status) {
        if (status == null || (status != 0 && status != 1)) {
            throw new BizException(ErrorCode.PARAM_INVALID, "状态不正确");
        }
        AdminCouponVO existing = couponMapper.selectAdminById(id);
        if (existing == null) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "优惠券不存在");
        }
        if (status == 1 && existing.getValidEnd() != null
                && existing.getValidEnd().isBefore(LocalDateTime.now())) {
            throw new BizException(ErrorCode.PARAM_INVALID, "该券已超过有效期，不能重新上架");
        }
        if (status == 1 && existing.getRemainQty() != null && existing.getRemainQty() <= 0
                && existing.getTotalQty() != null && existing.getTotalQty() > 0
                && existing.getClaimedCount() != null
                && existing.getClaimedCount() >= existing.getTotalQty()) {
            throw new BizException(ErrorCode.PARAM_INVALID, "该券已全部领完，请先追加发行总量再上架");
        }
        couponMapper.updateStatus(id, status);
    }

    /* ================= 内部方法 ================= */

    private AdminCouponVO load(Long id) {
        AdminCouponVO vo = couponMapper.selectAdminById(id);
        if (vo == null) {
            throw new BizException(ErrorCode.COUPON_UNAVAILABLE, "优惠券不存在");
        }
        fillState(vo);
        return vo;
    }

    /** 统一字段口径，屏蔽前端传值差异 */
    private void normalize(CouponSaveDTO dto) {
        if (dto.getName() != null) {
            dto.setName(dto.getName().trim());
        }
        if (dto.getScopeType() == null) {
            dto.setScopeType(0);
        }
        if (dto.getScopeType() == 0) {
            dto.setMovieId(null);
        }
        if (dto.getValidStart() != null) {
            dto.setValidStart(dto.getValidStart().withNano(0));
        }
        if (dto.getValidEnd() != null) {
            dto.setValidEnd(dto.getValidEnd().withNano(0));
        }

        int type = dto.getCouponType() == null ? 0 : dto.getCouponType();
        if (type == 1) {
            // 满减：面额 + 门槛
            dto.setDiscountRate(null);
            dto.setFaceValue(scale(dto.getFaceValue()));
            dto.setMinAmount(scale(dto.getMinAmount()));
        } else if (type == 2) {
            // 折扣：折扣率，面额固定 0
            dto.setFaceValue(BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP));
            dto.setMinAmount(scale(dto.getMinAmount()));
            if (dto.getDiscountRate() != null) {
                dto.setDiscountRate(dto.getDiscountRate().setScale(2, RoundingMode.HALF_UP));
            }
        } else if (type == 3) {
            // 立减：面额，门槛固定 0
            dto.setDiscountRate(null);
            dto.setFaceValue(scale(dto.getFaceValue()));
            dto.setMinAmount(BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP));
        }
    }

    private BigDecimal scale(BigDecimal v) {
        return (v == null ? BigDecimal.ZERO : v).setScale(2, RoundingMode.HALF_UP);
    }

    private void validate(CouponSaveDTO dto) {
        LocalDateTime now = LocalDateTime.now();

        if (dto.getValidStart() == null || dto.getValidEnd() == null) {
            throw new BizException(ErrorCode.PARAM_INVALID, "请选择有效期");
        }
        if (!dto.getValidEnd().isAfter(dto.getValidStart())) {
            throw new BizException(ErrorCode.PARAM_INVALID, "有效期结束时间必须晚于开始时间");
        }
        if (!dto.getValidEnd().isAfter(now)) {
            throw new BizException(ErrorCode.PARAM_INVALID, "有效期结束时间必须晚于当前时间");
        }

        int type = dto.getCouponType() == null ? 0 : dto.getCouponType();
        if (type == 1) {
            if (dto.getFaceValue() == null || dto.getFaceValue().signum() <= 0) {
                throw new BizException(ErrorCode.PARAM_INVALID, "满减券请填写大于 0 的减免金额");
            }
            if (dto.getMinAmount() == null || dto.getMinAmount().signum() <= 0) {
                throw new BizException(ErrorCode.PARAM_INVALID, "满减券请填写大于 0 的使用门槛");
            }
            if (dto.getFaceValue().compareTo(dto.getMinAmount()) > 0) {
                throw new BizException(ErrorCode.PARAM_INVALID, "满减金额不能大于使用门槛");
            }
        } else if (type == 2) {
            if (dto.getDiscountRate() == null
                    || dto.getDiscountRate().compareTo(new BigDecimal("0.01")) < 0
                    || dto.getDiscountRate().compareTo(new BigDecimal("0.99")) > 0) {
                throw new BizException(ErrorCode.PARAM_INVALID, "折扣请填写 0.1~9.9 折之间的值");
            }
        } else if (type == 3) {
            if (dto.getFaceValue() == null || dto.getFaceValue().signum() <= 0) {
                throw new BizException(ErrorCode.PARAM_INVALID, "立减券请填写大于 0 的减免金额");
            }
        } else {
            throw new BizException(ErrorCode.PARAM_INVALID, "券类型不正确");
        }

        if (dto.getTotalQty() == null || dto.getTotalQty() < 1) {
            throw new BizException(ErrorCode.PARAM_INVALID, "发行总量至少为 1");
        }

        if (dto.getScopeType() != null && dto.getScopeType() == 1) {
            if (dto.getMovieId() == null) {
                throw new BizException(ErrorCode.PARAM_INVALID, "指定影片券请选择影片");
            }
            if (couponMapper.countMovie(dto.getMovieId()) == 0) {
                throw new BizException(ErrorCode.PARAM_INVALID, "所选影片不存在");
            }
        }
    }

    /** 判断券的核心权益字段是否与已发放的版本一致 */
    private boolean sameRights(AdminCouponVO existing, CouponSaveDTO dto) {
        return eqInt(existing.getCouponType(), dto.getCouponType())
                && eqDecimal(existing.getFaceValue(), dto.getFaceValue())
                && eqDecimal(existing.getDiscountRate(), dto.getDiscountRate())
                && eqDecimal(existing.getMinAmount(), dto.getMinAmount())
                && eqInt(existing.getScopeType(), dto.getScopeType())
                && eqLong(existing.getMovieId(), dto.getMovieId())
                && eqTime(existing.getValidStart(), dto.getValidStart());
    }

    private boolean eqInt(Integer a, Integer b) {
        return a == null ? b == null : a.equals(b);
    }

    private boolean eqLong(Long a, Long b) {
        return a == null ? b == null : a.equals(b);
    }

    private boolean eqDecimal(BigDecimal a, BigDecimal b) {
        if (a == null && b == null) {
            return true;
        }
        if (a == null || b == null) {
            return false;
        }
        return a.compareTo(b) == 0;
    }

    private boolean eqTime(LocalDateTime a, LocalDateTime b) {
        if (a == null && b == null) {
            return true;
        }
        if (a == null || b == null) {
            return false;
        }
        return a.withNano(0).equals(b.withNano(0));
    }

    private void applyFields(Coupon coupon, CouponSaveDTO dto) {
        coupon.setName(dto.getName());
        coupon.setCouponType(dto.getCouponType());
        coupon.setFaceValue(dto.getFaceValue());
        coupon.setDiscountRate(dto.getDiscountRate());
        coupon.setMinAmount(dto.getMinAmount());
        coupon.setValidStart(dto.getValidStart());
        coupon.setValidEnd(dto.getValidEnd());
        coupon.setScopeType(dto.getScopeType());
        coupon.setMovieId(dto.getMovieId());
    }

    /** 券编号：CP + 10 位递增序号，与种子数据保持同一格式 */
    private String nextCouponNo() {
        String max = couponMapper.selectMaxCouponNo();
        long next = 1;
        if (max != null && max.length() > 2) {
            try {
                next = Long.parseLong(max.substring(2)) + 1;
            } catch (NumberFormatException ignored) {
                // 不符合预期格式时从 1 开始，唯一索引兜底
            }
        }
        return String.format("CP%010d", next);
    }

    private void fillState(AdminCouponVO vo) {
        LocalDateTime now = LocalDateTime.now();
        if (vo.getStatus() != null && vo.getStatus() == 0) {
            vo.setState(3);
        } else if (vo.getValidStart() != null && now.isBefore(vo.getValidStart())) {
            vo.setState(0);
        } else if (vo.getValidEnd() != null && now.isAfter(vo.getValidEnd())) {
            vo.setState(2);
        } else {
            vo.setState(1);
        }
    }
}
