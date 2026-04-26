<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, RouterView, useRoute } from 'vue-router'

import { getAppName } from '../config/env'
import { fetchPublicEvent } from '../services/public'

const appName = getAppName()
const route = useRoute()
const isEventDetailView = computed(
  () =>
    route.name === 'public-event' ||
    route.name === 'public-registration-success' ||
    route.name === 'public-ticket-search',
)
const dynamicEventTitle = ref('')
const headerTitle = computed(() => dynamicEventTitle.value || appName)

watch(
  () => [route.name, route.params.slug],
  async ([routeName, slug]) => {
    if (
      (routeName === 'public-event' ||
        routeName === 'public-registration-success' ||
        routeName === 'public-ticket-search') &&
      typeof slug === 'string' &&
      slug.length > 0
    ) {
      try {
        const event = await fetchPublicEvent(slug)
        dynamicEventTitle.value = event?.name || appName
      } catch {
        dynamicEventTitle.value = appName
      }
      return
    }

    dynamicEventTitle.value = ''
  },
  { immediate: true },
)
</script>

<template>
  <div :class="['public-layout', { 'public-layout--event': isEventDetailView }]">
    <header :class="['topbar', { 'topbar--overlay': isEventDetailView }]">
      <RouterLink
        v-if="!isEventDetailView"
        :class="['nav-chip', { 'nav-chip--light': isEventDetailView }]"
        :to="{ name: 'login' }"
      >
        Admin
      </RouterLink>
      <RouterLink :class="['brand-link', { 'brand-link--light': isEventDetailView }]" :to="{ name: 'public-home' }">
        {{ headerTitle }}
      </RouterLink>
    </header>

    <main :class="['page-shell', 'public-page', { 'public-page--event': isEventDetailView }]">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.topbar {
  position: sticky;
  top: 0;
  z-index: 20;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 18px 24px;
  background: rgba(248, 251, 255, 0.84);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(203, 213, 225, 0.8);
}

.topbar--overlay {
  position: absolute;
  left: 0;
  right: 0;
  background: transparent;
  border-bottom: none;
  backdrop-filter: none;
}

@media (max-width: 720px) {
  .topbar {
    padding-left: 16px;
    padding-right: 16px;
  }

  .topbar--overlay {
    padding-top: 12px;
    padding-bottom: 10px;
  }
}
</style>
