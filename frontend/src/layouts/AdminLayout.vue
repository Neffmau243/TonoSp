<script setup>
import { computed } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'

import { getAppName } from '../config/env'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const appName = getAppName()

const adminLabel = computed(
  () => auth.state.admin?.full_name || auth.state.admin?.username || 'Administrador',
)

async function handleLogout() {
  auth.logout()
  await router.push({ name: 'login' })
}
</script>

<template>
  <div class="admin-shell">
    <aside class="admin-sidebar">
      <RouterLink class="brand-link brand-link--light" :to="{ name: 'admin-dashboard' }">
        {{ appName }}
      </RouterLink>
      <p class="sidebar-caption">Panel administrativo del evento.</p>

      <nav class="admin-nav">
        <RouterLink class="admin-link" :to="{ name: 'admin-dashboard' }">Resumen</RouterLink>
        <RouterLink class="admin-link" :to="{ name: 'admin-events' }">Eventos</RouterLink>
        <RouterLink class="admin-link" :to="{ name: 'admin-guests' }">Invitados</RouterLink>
      </nav>
    </aside>

    <div class="admin-main">
      <header class="admin-header">
        <div>
          <p class="eyebrow">Sesión activa</p>
          <strong>{{ adminLabel }}</strong>
        </div>

        <div class="actions-inline">
          <RouterLink class="nav-chip" :to="{ name: 'public-home' }">Ver página pública</RouterLink>
          <button class="button-secondary" type="button" @click="handleLogout">
            Cerrar sesión
          </button>
        </div>
      </header>

      <main class="admin-content">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<style scoped>
.admin-shell {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 260px minmax(0, 1fr);
}

.admin-sidebar {
  padding: 24px;
  background: #0f172a;
  color: #e2e8f0;
}

.sidebar-caption {
  margin: 12px 0 0;
  color: #94a3b8;
}

.admin-nav {
  display: grid;
  gap: 8px;
  margin-top: 28px;
}

.admin-link {
  display: block;
  padding: 12px 14px;
  border-radius: 12px;
  color: #cbd5e1;
  transition: background-color 0.2s ease;
}

.admin-link.router-link-active {
  background: rgba(255, 255, 255, 0.08);
  color: #ffffff;
}

.admin-main {
  min-width: 0;
}

.admin-header {
  position: sticky;
  top: 0;
  z-index: 15;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 20px 28px;
  background: rgba(248, 251, 255, 0.88);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid #d8e0ec;
}

.admin-content {
  display: grid;
  gap: 24px;
  padding: 28px;
}

@media (max-width: 1199px) {
  .admin-shell {
    grid-template-columns: 1fr;
  }

  .admin-sidebar {
    display: grid;
    gap: 16px;
  }

  .admin-nav {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    margin-top: 0;
  }
}

@media (max-width: 720px) {
  .admin-header,
  .admin-content {
    padding-left: 16px;
    padding-right: 16px;
  }

  .admin-nav {
    grid-template-columns: 1fr;
  }
}
</style>
