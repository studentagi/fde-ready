<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { stages, countPrefix, doneAll, totalAll } from '../../course'

const counts = ref<Record<string, number>>({})
const done = ref(0)
const all = totalAll()

function refresh() {
  const next: Record<string, number> = {}
  for (const s of stages) next[s.key] = countPrefix(s.key)
  counts.value = next
  done.value = doneAll()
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
    <div class="total">
      <span class="t-label">学习进度</span>
      <span class="t-track"><span class="t-fill" :style="{ width: (all ? Math.round((done / all) * 100) : 0) + '%' }"></span></span>
      <span class="t-num">{{ done }} / {{ all }}</span>
    </div>
    <a
      v-for="s in stages"
      :key="s.key"
      :href="s.link"
      class="row"
      :class="{ 'not-ready': !s.ready }"
      :style="{ '--c': s.color }"
    >
      <span class="bar" aria-hidden="true"></span>
      <span class="num">{{ s.num }}</span>
      <span class="title">{{ s.title }}</span>
      <span class="short">{{ s.short }}</span>
      <span class="foot">
        <span v-if="s.ready" class="prog">
          <span class="track"><span class="fill" :style="{ width: pct(s) + '%' }"></span></span>
          <span class="tally">{{ counts[s.key] || 0 }}/{{ s.total }}</span>
        </span>
        <span v-else class="badge">编写中</span>
      </span>
    </a>
  </div>
</template>

<style scoped>
.chain {
  border-top: 1px solid var(--vp-c-divider);
}
.total {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 10px 12px 0;
  font-size: 12.5px;
  color: var(--vp-c-text-3);
  font-variant-numeric: tabular-nums;
}
.total .t-label {
  letter-spacing: 0.1em;
}
.total .t-track {
  flex: 1;
  max-width: 220px;
  height: 4px;
  border-radius: 2px;
  background: var(--vp-c-divider);
  overflow: hidden;
}
.total .t-fill {
  display: block;
  height: 100%;
  background: var(--vp-c-brand-1);
  transition: width 0.3s ease;
}
.total .t-num {
  color: var(--vp-c-text-2);
}
.row {
  display: grid;
  grid-template-columns: 4px 44px 116px minmax(0, 1fr) auto;
  align-items: center;
  gap: 14px;
  padding: 15px 10px 15px 0;
  border-bottom: 1px solid var(--vp-c-divider);
  color: inherit;
  transition: background 0.15s;
}
.row:hover {
  background: var(--vp-c-brand-soft);
}
.row .bar {
  width: 4px;
  height: 22px;
  background: var(--c);
  border-radius: 2px;
}
.row .num {
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  font-weight: 600;
  color: var(--vp-c-text-3);
  font-variant-numeric: tabular-nums;
}
.row .title {
  font-size: 16px;
  font-weight: 700;
  color: var(--vp-c-text-1);
}
.row .short {
  font-size: 13px;
  line-height: 1.6;
  color: var(--vp-c-text-2);
}
.row .foot {
  font-variant-numeric: tabular-nums;
  font-size: 12px;
  color: var(--vp-c-text-3);
  white-space: nowrap;
}
.row .prog {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}
.row .track {
  width: 54px;
  height: 3px;
  border-radius: 2px;
  background: var(--vp-c-divider);
  overflow: hidden;
}
.row .fill {
  display: block;
  height: 100%;
  background: var(--c);
  transition: width 0.3s ease;
}
.row .badge {
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--vp-c-default-soft);
}
.row.not-ready {
  opacity: 0.72;
}
.row.not-ready:hover {
  opacity: 1;
}
@media (max-width: 760px) {
  .row {
    grid-template-columns: 4px 32px minmax(0, 1fr) auto;
    gap: 10px;
    padding: 13px 6px 13px 0;
  }
  .row .short {
    display: none;
  }
  .row .track {
    display: none;
  }
}
</style>
