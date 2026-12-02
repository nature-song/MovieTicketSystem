/** 后端统一响应体 */
export interface ApiResult<T> {
  code: number
  message: string
  data: T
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
