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
}
