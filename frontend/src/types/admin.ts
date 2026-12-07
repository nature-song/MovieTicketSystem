/** 管理端专属类型 */

/** 影院，对应后端 CinemaVO */
export interface CinemaVO {
  id: number
  cinemaNo: string
  name: string
  city: string
  address: string
  phone: string | null
  openTime: string | null
  closeTime: string | null
  intro: string | null
  status: number
  hallCount: number
}

/** 影厅，对应后端 HallVO */
export interface HallVO {
  id: number
  cinemaId: number
  cinemaName: string
  hallNo: string
  name: string
  hallType: number
  rowCount: number
  colCount: number
  seatCount: number
  status: number
}

/** 座位，对应后端 Seat */
export interface SeatLiteVO {
  hallId: number
  rowNo: number
  colNo: number
  seatType: number
}
