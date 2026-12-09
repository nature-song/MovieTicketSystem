package com.cinema.module.coupon.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.coupon.service.CouponService;
import com.cinema.module.coupon.vo.CouponTemplateVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 领券中心：浏览可领取的优惠券并领取。
 */
@Tag(name = "优惠券-领券中心", description = "可领取优惠券与领取")
@RestController
@RequestMapping("/api/v1/coupons")
@RequiredArgsConstructor
public class CouponCenterController {

    private final CouponService couponService;

    @Operation(summary = "可领取的优惠券列表")
    @GetMapping("/claimable")
    public R<List<CouponTemplateVO>> claimable() {
        return R.ok(couponService.claimable(UserContext.getUserId()));
    }

    @Operation(summary = "领取优惠券（同一券每人限领一张）")
    @PostMapping("/{id}/claim")
    public R<Void> claim(@PathVariable Long id) {
        couponService.claim(UserContext.getUserId(), id);
        return R.ok();
    }
}
