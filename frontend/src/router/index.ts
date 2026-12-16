import { createRouter, createWebHistory } from 'vue-router'

import { useAdminStore } from '@/stores/admin'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'movies',
      component: () => import('@/views/MovieListView.vue'),
      meta: { public: true, title: '影片' },
    },
    {
      path: '/movies/:id',
      name: 'movieDetail',
      component: () => import('@/views/MovieDetailView.vue'),
      meta: { public: true, title: '影片详情' },
    },
    {
      path: '/schedules/:id/seats',
      name: 'seatSelect',
      component: () => import('@/views/SeatSelectView.vue'),
      meta: { public: true, title: '选座' },
    },
    {
      path: '/snacks',
      name: 'snacks',
      component: () => import('@/views/ConcessionView.vue'),
      meta: { public: true, title: '卖品' },
    },
    {
      path: '/coupons',
      name: 'coupons',
      component: () => import('@/views/CouponListView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/orders',
      name: 'orders',
      component: () => import('@/views/OrderListView.vue'),
      meta: { title: '我的订单' },
    },
    {
      path: '/orders/:id',
      name: 'orderDetail',
      component: () => import('@/views/OrderDetailView.vue'),
      meta: { title: '订单详情' },
    },
    {
      path: '/orders/:id/pay',
      name: 'pay',
      component: () => import('@/views/PayView.vue'),
      meta: { title: '收银台' },
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: { public: true, title: '登录' },
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('@/views/RegisterView.vue'),
      meta: { public: true, title: '注册' },
    },
    {
      path: '/settings',
      name: 'settings',
      component: () => import('@/views/SettingsView.vue'),
      meta: { title: '个人设置' },
    },

    /* ---------------- 管理端 ---------------- */
    {
      path: '/admin/login',
      name: 'adminLogin',
      component: () => import('@/views/admin/AdminLoginView.vue'),
      meta: { adminPublic: true, title: '管理后台登录' },
    },
    {
      path: '/admin',
      component: () => import('@/views/admin/AdminLayout.vue'),
      meta: { admin: true },
      children: [
        {
          path: '',
          name: 'adminDashboard',
          component: () => import('@/views/admin/AdminDashboardView.vue'),
          meta: { title: '概览' },
        },
        {
          path: 'movies',
          name: 'adminMovies',
          component: () => import('@/views/admin/AdminMovieView.vue'),
          meta: { title: '影片管理' },
        },
        {
          path: 'cinemas',
          name: 'adminCinemas',
          component: () => import('@/views/admin/AdminCinemaView.vue'),
          meta: { title: '影院管理' },
        },
        {
          path: 'halls',
          name: 'adminHalls',
          component: () => import('@/views/admin/AdminHallView.vue'),
          meta: { title: '影厅管理' },
        },
        {
          path: 'schedules',
          name: 'adminSchedules',
          component: () => import('@/views/admin/AdminScheduleView.vue'),
          meta: { title: '排片管理' },
        },
        {
          path: 'orders',
          name: 'adminOrders',
          component: () => import('@/views/admin/AdminOrderView.vue'),
          meta: { title: '订单管理' },
        },
        {
          path: 'concessions',
          name: 'adminConcessions',
          component: () => import('@/views/admin/AdminConcessionView.vue'),
          meta: { title: '卖品管理' },
        },
        {
          path: 'coupons',
          name: 'adminCoupons',
          component: () => import('@/views/admin/AdminCouponView.vue'),
          meta: { title: '优惠券管理' },
        },
        {
          path: 'refunds',
          name: 'adminRefunds',
          component: () => import('@/views/admin/AdminRefundView.vue'),
          meta: { title: '退票审核' },
        },
        {
          path: 'logs',
          name: 'adminLogs',
          component: () => import('@/views/admin/AdminLogView.vue'),
          meta: { title: '操作日志' },
        },
        {
          path: 'stats',
          name: 'adminStats',
          component: () => import('@/views/admin/AdminStatsView.vue'),
          meta: { title: '数据统计' },
        },
        {
          path: 'users',
          name: 'adminUsers',
          component: () => import('@/views/admin/AdminUserView.vue'),
          meta: { title: '用户管理' },
        },
        {
          path: 'comments',
          name: 'adminComments',
          component: () => import('@/views/admin/AdminCommentView.vue'),
          meta: { title: '评论管理' },
        },
        {
          path: 'accounts',
          name: 'adminAccounts',
          component: () => import('@/views/admin/AdminAccountView.vue'),
          meta: { title: '管理员账号' },
        },
      ],
    },

    {
      path: '/:pathMatch(.*)*',
      redirect: '/',
    },
  ],
})

router.beforeEach((to) => {
  // 管理端路由单独判断
  if (to.path.startsWith('/admin')) {
    const adminStore = useAdminStore()
    if (to.meta.adminPublic) {
      return adminStore.isLoggedIn ? { name: 'adminDashboard' } : true
    }
    if (!adminStore.isLoggedIn) {
      return { name: 'adminLogin', query: { redirect: to.fullPath } }
    }
    return true
  }

  const store = useUserStore()

  if (!to.meta.public && !store.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (store.isLoggedIn && (to.name === 'login' || to.name === 'register')) {
    return { name: 'movies' }
  }
  return true
})

router.afterEach((to) => {
  const title = to.meta.title as string | undefined
  document.title = title ? `${title} · 欣欣影院` : '欣欣影院'
})

export default router
