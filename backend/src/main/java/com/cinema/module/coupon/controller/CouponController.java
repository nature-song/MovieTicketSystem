package com.cinema.module.coupon.controller;

import com.cinema.common.result.R;
import com.cinema.common.util.UserContext;
import com.cinema.module.coupon.service.CouponService;
import com.cinema.module.coupon.vo.UserCouponVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 我的优惠券，对应接口清单 C-07。
 */
@Tag(name = "优惠券", description = "我的优惠券列表")
@RestController
@RequestMapping("/api/v1/user")
@RequiredArgsConstructor
public class CouponController {

    private final CouponService couponService;

    @Operation(summary = "我的优惠券（C-07）")
    @GetMapping("/coupons")
    public R<List<UserCouponVO>> myCoupons(@RequestParam(required = false) Integer status) {
        return R.ok(couponService.list(UserContext.getUserId(), status));
    }
}
