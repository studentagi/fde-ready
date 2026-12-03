<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { stages, countPrefix } from '../../course'

const counts = ref<Record<string, number>>({})

function refresh() {
  const next: Record<string, number> = {}
  for (const s of stages) next[s.key] = countPrefix(s.key)
  counts.value = next
}

onMounted(() => {
  refresh()
  window.addEventListener('fde-progress', refresh)
  window.addEventListener('storage', refresh)
})
onBeforeUnmount(() => {
  window.removeEventListener('fde-progress', refresh)
  window.removeEventListener('storage', refresh)
})

function pct(s: { total: number; key: string }) {
  if (!s.total) return 0
  return Math.round(((counts.value[s.key] || 0) / s.total) * 100)
}
</script>

<template>
  <div class="chain">
    <template v-for="(s, i) in stages" :key="s.key">
      <a :href="s.link" class="chain-node" :class="{ 'not-ready': !s.ready, entry: s.num === '00' }" :style="{ '--c': s.color }">
        <div class="chain-num">{{ s.num }}</div>
        <div class="chain-title">{{ s.title }}</div>
        <div class="chain-short">{{ s.short }}</div>
        <div class="chain-foot">
          <span v-if="s.ready" class="chain-progress">
            <span class="chain-bar"><span class="chain-bar-in" :style="{ width: pct(s) + '%' }"></span></span>
            <span>{{ counts[s.key] || 0 }}/{{ s.total }}</span>
          </span>
          <span v-else class="chain-badge">编写中</span>
        </div>
      </a>
      <span v-if="i < stages.length - 1" class="chain-arrow" aria-hidden="true">
        <svg width="28" height="12" viewBox="0 0 28 12" fill="none">
          <path d="M0 6h25M20 1l6 5-6 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </span>
    </template>
  </div>
</template>

<style scoped>
.chain {
  display: flex;
  align-items: stretch;
  gap: 6px;
}
.chain-node {
  flex: 1 1 0;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 18px 16px 14px;
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
  border-top: 3px solid var(--c);
  border-radius: 10px;
  color: inherit;
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}
.chain-node:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 28px -14px rgba(20, 20, 30, 0.25);
  border-color: var(--c);
}
.chain-node.not-ready {
  opacity: 0.7;
}
.chain-node.not-ready:hover {
  opacity: 1;
}
.chain-node.entry {
  flex: 0 0 128px;
  border-top-style: dashed;
  background: var(--vp-c-default-soft);
}
.chain-node.entry .chain-title {
  font-size: 16px;
}
.chain-node.entry .chain-short {
  font-size: 12px;
}
.chain-num {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: var(--c);
  font-variant-numeric: tabular-nums;
}
.chain-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--vp-c-text-1);
}
.chain-short {
  font-size: 13px;
  line-height: 1.55;
  color: var(--vp-c-text-2);
  flex: 1;
}
.chain-foot {
  display: flex;
  align-items: center;
  min-height: 18px;
  font-size: 12px;
  color: var(--vp-c-text-3);
}
.chain-progress {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-variant-numeric: tabular-nums;
}
.chain-bar {
  width: 56px;
  height: 4px;
  border-radius: 2px;
  background: var(--vp-c-divider);
  overflow: hidden;
}
.chain-bar-in {
  display: block;
  height: 100%;
  background: var(--c);
  transition: width 0.3s ease;
}
.chain-badge {
  padding: 1px 8px;
  border-radius: 999px;
  background: var(--vp-c-default-soft);
  color: var(--vp-c-text-3);
}
.chain-arrow {
  display: flex;
  align-items: center;
  color: var(--vp-c-text-3);
  flex: 0 0 auto;
}
@media (max-width: 1100px) {
  .chain {
    flex-wrap: wrap;
  }
  .chain-node {
    flex: 1 1 150px;
  }
  .chain-arrow {
    display: none;
  }
}
@media (max-width: 860px) {
  .chain {
    flex-direction: column;
  }
  .chain-arrow {
    display: none;
  }
}
</style>
