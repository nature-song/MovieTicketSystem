/** 后端统一响应体 */
export interface ApiResult<T> {
  code: number
  message: string
  data: T
}

/** 分页结果 */
export interface PageResult<T> {
  total: number
  page: number
  size: number
  records: T[]
}

/** 用户展示信息，对应后端 UserVO */
export interface UserVO {
  id: number
  userNo: string
  phone: string
  nickname: string
  avatar: string | null
  gender: number
  memberLevelId: number
  levelName: string
  discountRate: number
  points: number
  totalConsume: number
}

/** 登录返回，对应后端 LoginVO */
export interface LoginVO {
  token: string
  user: UserVO
}

/** 影片信息，对应后端 MovieVO */
export interface MovieVO {
  id: number
  movieNo: string
  title: string
  genre: string | null
  director: string | null
  actors: string | null
  country: string | null
  language: string | null
  duration: number
  releaseDate: string
  offlineDate: string | null
  intro: string | null
  poster: string | null
  avgScore: number
  commentCount: number
  /** 1 上架 / 0 下架，用户端接口不返回，管理端列表使用 */
  status?: number
}

/** 场次信息，对应后端 ScheduleVO */
export interface ScheduleVO {
  id: number
  scheduleNo: string
  cinemaId: number
  cinemaName: string
  city: string | null
  address: string | null
  hallId: number
  hallName: string
  hallType: number
  rowCount: number
  colCount: number
  movieId: number
  movieTitle: string
  showDate: string
  startTime: string
  endTime: string
  showType: number
  langType: number
  basePrice: number
  seatTotal: number
  seatSold: number
  availableSeats: number
  /** 1 售票 / 0 停售 / 2 已结束，仅管理端使用 */
  status?: number
}

/** 座位，对应后端 SeatVO。state: 0 可售 / 1 已售 / 2 锁定中 / 3 不可售 */
export interface SeatVO {
  id: number
  rowNo: number
  colNo: number
  seatType: number
  state: number
}

/** 选座页数据，对应后端 SeatMapVO */
export interface SeatMapVO {
  schedule: ScheduleVO
  seats: SeatVO[]
}

/** 订单座位 */
export interface OrderSeatVO {
  rowNo: number
  colNo: number
  seatType: number
}

/** 订单详情，对应后端 OrderVO。status: 0 待支付 / 1 已支付 / 2 已完成 / 3 已取消 / 4 退款中 / 5 已退款 */
export interface OrderVO {
  id: number
  orderNo: string
  status: number
  ticketCount: number
  totalAmount: number
  discountAmount: number
  couponAmount: number
  pointsAmount: number
  payAmount: number
  pickupCode: string | null
  expireTime: string
  payTime: string | null
  createdAt: string
  scheduleId: number
  movieTitle: string
  cinemaName: string
  hallName: string
  showDate: string
  startTime: string
  endTime: string
  seats: OrderSeatVO[]
}

/** 我的订单列表项，对应后端 OrderListItemVO */
export interface OrderListItemVO {
  id: number
  orderNo: string
  status: number
  ticketCount: number
  payAmount: number
  pickupCode: string | null
  expireTime: string
  createdAt: string
  movieTitle: string
  poster: string | null
  cinemaName: string
  hallName: string
  showDate: string
  startTime: string
}

/** 各状态订单数量 */
export interface OrderStatusCountVO {
  status: number
  total: number
}

/** 会员等级 */
export interface MemberLevelVO {
  id: number
  levelNo: number
  levelName: string
  minConsume: number
  discountRate: number
  pointRate: number
}

/** 会员成长进度 */
export interface MemberProgressVO {
  currentLevel: MemberLevelVO
  nextLevel: MemberLevelVO | null
  totalConsume: number
  currentThreshold: number
  nextThreshold: number | null
  progress: number
  remainingAmount: number
}

/** 管理员信息，对应后端 AdminVO */
export interface AdminVO {
  id: number
  username: string
  realName: string
  cinemaId: number | null
  cinemaName: string | null
  /** 1 影院管理员 / 2 超级管理员 */
  role: number
}

/** 管理员登录返回 */
export interface AdminLoginVO {
  token: string
  admin: AdminVO
}

/** 管理端概览数据 */
export interface StatsOverviewVO {
  todayBoxOffice: number
  todayOrders: number
  todayTickets: number
  monthBoxOffice: number
}

/** 订单状态元信息，供各页面复用 */
export const ORDER_STATUS: Record<number, string> = {
  0: '待支付',
  1: '已支付',
  2: '已完成',
  3: '已取消',
  4: '退款中',
  5: '已退款',
}

/** 个人资料，比 UserVO 多出性别、生日、邮箱与注册时间 */
export interface UserProfileVO {
  id: number
  userNo: string
  phone: string
  nickname: string
  avatar: string | null
  gender: number
  birthday: string | null
  email: string | null
  levelName: string | null
  discountRate: number | null
  points: number
  totalConsume: number
  createdAt: string
}

/** 用户持有的优惠券 */
export interface UserCouponVO {
  id: number
  couponId: number
  name: string
  /** 1 满减 / 2 折扣 / 3 立减 */
  couponType: number
  faceValue: number
  discountRate: number | null
  minAmount: number
  validStart: string
  validEnd: string
  /** 0 全场通用 / 1 指定影片 */
  scopeType: number
  movieId: number | null
  movieTitle: string | null
  /** 0 未使用 / 1 已使用 / 2 已过期 */
  status: number
  receiveTime: string
  useTime: string | null
}
