import { request } from '@/utils/request'
import { adminRequest } from '@/utils/adminRequest'

export interface ProductVO {
  id: number
  productNo: string
  cinemaId: number
  cinemaName: string
  category: string | null
  name: string
  price: number
  stock: number
  image: string | null
  status: number
}

export interface ConcessionItemVO {
  productId: number
  productName: string
  price: number
  quantity: number
}

export interface ConcessionOrderVO {
  id: number
  orderNo: string
  userId: number
  userPhone: string
  cinemaId: number
  cinemaName: string
  totalAmount: number
  pickupCode: string | null
  status: number
  payTime: string | null
  createdAt: string
  items: ConcessionItemVO[]
}

export function listProducts(cinemaId: number) {
  return request<ProductVO[]>({ url: '/concessions/products', method: 'get', params: { cinemaId } })
}

export function createConcessionOrder(cinemaId: number, items: { productId: number; quantity: number }[]) {
  return request<ConcessionOrderVO>({ url: '/concessions/orders', method: 'post', data: { cinemaId, items } })
}

export function payConcessionOrder(id: number) {
  return request<ConcessionOrderVO>({ url: `/concessions/orders/${id}/pay`, method: 'post' })
}

export function cancelConcessionOrder(id: number) {
  return request<void>({ url: `/concessions/orders/${id}/cancel`, method: 'put' })
}

export function listMyConcessionOrders() {
  return request<ConcessionOrderVO[]>({ url: '/concessions/orders', method: 'get' })
}

/* ---------------- 管理端 ---------------- */

export function listAdminProducts(cinemaId: number) {
  return adminRequest<ProductVO[]>({ url: '/concessions/products', method: 'get', params: { cinemaId } })
}

export function updateAdminProduct(id: number, data: { name: string; category: string; price: number; stock: number; status: number }) {
  return adminRequest<void>({ url: `/concessions/products/${id}`, method: 'put', data })
}

export function listAdminConcessionOrders(status?: number) {
  return adminRequest<ConcessionOrderVO[]>({ url: '/concessions/orders', method: 'get', params: status === undefined ? undefined : { status } })
}

export function verifyConcessionOrder(id: number) {
  return adminRequest<void>({ url: `/concessions/orders/${id}/verify`, method: 'put' })
}
