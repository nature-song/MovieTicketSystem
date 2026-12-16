package com.cinema.module.coupon.mapper;

import com.cinema.module.coupon.vo.UserCouponVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface CouponMapper {

    List<UserCouponVO> selectUserCoupons(@Param("userId") Long userId,
                                         @Param("status") Integer status);

    UserCouponVO selectUserCoupon(@Param("userId") Long userId,
                                  @Param("id") Long id);

    /** 标记为已使用并绑定订单，带 status=0 条件避免重复使用 */
    int markUsed(@Param("id") Long id, @Param("orderId") Long orderId);

    /** 订单取消或退款后返还优惠券 */
    int releaseByOrderId(@Param("orderId") Long orderId);

    /** 返还已关联「已取消」订单的优惠券（定时任务取消的订单不会走应用层） */
    int releaseCancelled(@Param("userId") Long userId);

    /** 把已过期但状态仍为未使用的券置为已过期 */
    int expireOverdue(@Param("userId") Long userId);
    /* ---------------- 领券中心 ---------------- */

    java.util.List<com.cinema.module.coupon.vo.CouponTemplateVO> selectClaimable(
            @Param("userId") Long userId);

    com.cinema.module.coupon.vo.CouponTemplateVO selectTemplate(@Param("id") Long id);

    /** 原子扣减剩余数量，返回 0 表示已领完 */
    int decreaseRemain(@Param("id") Long id);

    int insertUserCoupon(@Param("userId") Long userId, @Param("couponId") Long couponId);

    long countUserCoupon(@Param("userId") Long userId, @Param("couponId") Long couponId);

    /* ---------------- 管理端：券模板 ---------------- */

    List<com.cinema.module.coupon.vo.AdminCouponVO> selectAdminPage(
            @Param("keyword") String keyword,
            @Param("status") Integer status,
            @Param("offset") int offset,
            @Param("size") int size);

    long countAdmin(@Param("keyword") String keyword, @Param("status") Integer status);

    com.cinema.module.coupon.vo.AdminCouponVO selectAdminById(@Param("id") Long id);

    /** 当前最大券编号，用于生成下一个编号 */
    String selectMaxCouponNo();

    /** 校验指定影片是否存在（不区分上下架） */
    long countMovie(@Param("id") Long movieId);

    int insertCoupon(com.cinema.module.coupon.entity.Coupon coupon);

    int updateCoupon(com.cinema.module.coupon.entity.Coupon coupon);

    int updateStatus(@Param("id") Long id, @Param("status") Integer status);
}
