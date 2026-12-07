package com.cinema.common.constant;

/**
 * 业务错误码。
 *
 * 3xxx 段严格对应系统设计报告 3.3 节「错误码约定」；
 * 报告未定义的场景按同段向后延伸，不与已定义码冲突。
 */
public final class ErrorCode {

    private ErrorCode() {
    }

    public static final int SUCCESS = 200;

    /** 参数校验失败 */
    public static final int PARAM_INVALID = 1001;
    /** 请求方法不支持 */
    public static final int METHOD_NOT_SUPPORTED = 1002;

    /** 未登录或令牌失效 */
    public static final int UNAUTHORIZED = 2001;
    /** 无访问权限（普通用户访问管理端接口） */
    public static final int FORBIDDEN = 2002;

    /* ---------- 报告 3.3 已定义 ---------- */

    /** 场次不存在或已停售 */
    public static final int SCHEDULE_NOT_FOUND = 3001;
    /** 座位已被占用 */
    public static final int SEAT_OCCUPIED = 3002;
    /** 超过单笔限购数量 */
    public static final int PURCHASE_LIMIT_EXCEEDED = 3003;
    /** 订单不存在或不属于当前用户 */
    public static final int ORDER_NOT_FOUND = 3004;
    /** 订单状态不允许此操作 */
    public static final int ORDER_STATUS_INVALID = 3005;
    /** 锁座已超时 */
    public static final int ORDER_EXPIRED = 3006;
    /** 优惠券不可用 */
    public static final int COUPON_UNAVAILABLE = 3007;
    /** 积分不足 */
    public static final int POINTS_INSUFFICIENT = 3008;
    /** 已超过退票时间 */
    public static final int REFUND_TIME_EXCEEDED = 3009;

    /* ---------- 报告未定义，按段延伸 ---------- */

    /** 影片不存在或已下映 */
    public static final int MOVIE_NOT_FOUND = 3010;
    /** 座位不存在 */
    public static final int SEAT_NOT_FOUND = 3011;
    /** 座位不可售 */
    public static final int SEAT_NOT_AVAILABLE = 3012;
    /** 场次已开场，不可购票 */
    public static final int SCHEDULE_ENDED = 3013;

    /** 账号或密码错误 */
    public static final int LOGIN_FAILED = 2003;
    /** 账号已被冻结 */
    public static final int ACCOUNT_DISABLED = 2004;
    /** 手机号已注册 */
    public static final int PHONE_EXISTS = 2005;
    /** 手机号未注册 */
    public static final int ACCOUNT_NOT_FOUND = 2006;
    /** 管理员账号或密码错误 */
    public static final int ADMIN_LOGIN_FAILED = 2007;
    /** 管理员账号已停用 */
    public static final int ADMIN_DISABLED = 2008;

    /** 影院不存在 */
    public static final int CINEMA_NOT_FOUND = 3020;
    /** 影厅不存在 */
    public static final int HALL_NOT_FOUND = 3021;
    /** 影院仍有未结束场次 */
    public static final int CINEMA_IN_USE = 3022;
    /** 影厅仍有未结束场次 */
    public static final int HALL_IN_USE = 3023;
    /** 文件上传失败 */
    public static final int FILE_UPLOAD_FAILED = 3024;
    /** 排片时间冲突 */
    public static final int SCHEDULE_CONFLICT = 3025;
    /** 影片不在上映期内 */
    public static final int MOVIE_NOT_IN_PERIOD = 3026;
    /** 场次超出影院营业时间 */
    public static final int OUT_OF_BUSINESS_HOURS = 3027;

    /** 本月退票次数已达上限 */
    public static final int REFUND_LIMIT_EXCEEDED = 3028;

    /** 系统内部错误 */
    public static final int SYSTEM_ERROR = 4001;
}
