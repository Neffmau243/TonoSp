import { createRouter, createWebHistory } from 'vue-router'

import { getAppName } from '../config/env'
import AdminLayout from '../layouts/AdminLayout.vue'
import PublicLayout from '../layouts/PublicLayout.vue'
import { useAuthStore } from '../stores/auth'
import LoginView from '../views/auth/LoginView.vue'
import AdminDashboardView from '../views/admin/AdminDashboardView.vue'
import AdminEventsView from '../views/admin/AdminEventsView.vue'
import AdminGuestsView from '../views/admin/AdminGuestsView.vue'
import GuestEventView from '../views/public/GuestEventView.vue'
import PublicEventResolverView from '../views/public/PublicEventResolverView.vue'
import GuestRegistrationSuccessView from '../views/public/GuestRegistrationSuccessView.vue'
import GuestTicketSearchView from '../views/public/GuestTicketSearchView.vue'

const routes = [
  {
    path: '/',
    redirect: { name: 'public-home' },
  },
  {
    path: '/evento',
    component: PublicLayout,
    children: [
      {
        path: '',
        name: 'public-home',
        component: PublicEventResolverView,
        meta: { title: 'Evento público' },
      },
      {
        path: ':slug',
        name: 'public-event',
        component: GuestEventView,
        props: true,
        meta: { title: 'Registro de invitado' },
      },
      {
        path: ':slug/registro/:ticketCode',
        name: 'public-registration-success',
        component: GuestRegistrationSuccessView,
        props: true,
        meta: { title: 'Registro confirmado' },
      },
      {
        path: ':slug/buscar-entrada',
        name: 'public-ticket-search',
        component: GuestTicketSearchView,
        props: true,
        meta: { title: 'Buscar entrada' },
      },
    ],
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { guestOnly: true, title: 'Login admin' },
  },
  {
    path: '/admin',
    component: AdminLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'admin-dashboard',
        component: AdminDashboardView,
        meta: { requiresAuth: true, title: 'Panel admin' },
      },
      {
        path: 'events',
        name: 'admin-events',
        component: AdminEventsView,
        meta: { requiresAuth: true, title: 'Eventos' },
      },
      {
        path: 'guests',
        name: 'admin-guests',
        component: AdminGuestsView,
        meta: { requiresAuth: true, title: 'Invitados' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()

  await auth.bootstrapAuth()

  if (to.meta.requiresAuth && !auth.isAuthenticated()) {
    return {
      name: 'login',
      query: { redirect: to.fullPath },
    }
  }

  if (to.meta.guestOnly && auth.isAuthenticated()) {
    const redirect =
      typeof to.query.redirect === 'string' && to.query.redirect.length > 0
        ? to.query.redirect
        : null

    return redirect || { name: 'admin-dashboard' }
  }

  return true
})

router.afterEach((to) => {
  const appName = getAppName()
  document.title = to.meta.title ? `${to.meta.title} | ${appName}` : appName
})

export default router
