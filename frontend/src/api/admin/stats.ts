import type { StatsOverviewVO } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export function getStatsOverview() {
  return adminRequest<StatsOverviewVO>({ url: '/stats/overview', method: 'get' })
}
