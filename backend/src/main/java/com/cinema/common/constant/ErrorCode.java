package com.cinema.common.constant;

/**
 * 业务错误码。分段规则见系统设计报告 3.3 节：
 * 1xxx 通用  2xxx 认证与权限  3xxx 业务规则  4xxx 参数校验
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
    /** 无访问权限 */
    public static final int FORBIDDEN = 2002;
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
    /** 没有管理权限 */
    public static final int ADMIN_FORBIDDEN = 2009;

    /** 影片不存在 */
    public static final int MOVIE_NOT_FOUND = 3010;
    /** 场次不存在 */
    public static final int SCHEDULE_NOT_FOUND = 3011;
    /** 订单不存在 */
    public static final int ORDER_NOT_FOUND = 3012;
    /** 场次已开场，不可购票 */
    public static final int SCHEDULE_ENDED = 3013;
    /** 座位不存在 */
    public static final int SEAT_NOT_FOUND = 3014;
    /** 座位不可售 */
    public static final int SEAT_NOT_AVAILABLE = 3015;
    /** 座位已被占用 */
    public static final int SEAT_OCCUPIED = 3016;
    /** 订单状态不允许该操作 */
    public static final int ORDER_STATUS_INVALID = 3017;
    /** 订单已超时 */
    public static final int ORDER_EXPIRED = 3018;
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

    /** 系统内部错误 */
    public static final int SYSTEM_ERROR = 4001;
}
