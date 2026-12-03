<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { stages, countPrefix, totalAll } from '../../course'

const tick = ref(0)
const total = totalAll()

const rows = computed(() => {
  void tick.value
  return stages.map((s) => ({ ...s, done: countPrefix(s.key) }))
})
const done = computed(() => rows.value.reduce((a, r) => a + r.done, 0))
const pct = computed(() => (total ? Math.round((done.value / total) * 100) : 0))

function refresh() {
  tick.value++
}
onMounted(() => {
  window.addEventListener('fde-progress', refresh)
  window.addEventListener('storage', refresh)
})
onBeforeUnmount(() => {
  window.removeEventListener('fde-progress', refresh)
  window.removeEventListener('storage', refresh)
})
</script>

<template>
  <section class="ps">
    <div class="ps-head">
      <div>
        <div class="ps-eyebrow">学习进度</div>
        <div class="ps-num">{{ done }} <span>/ {{ total }} 项</span></div>
      </div>
      <div class="ps-pct">{{ pct }}%</div>
    </div>
    <div class="ps-bar"><span :style="{ width: pct + '%' }"></span></div>
    <div class="ps-rows">
      <div v-for="r in rows" :key="r.key" class="ps-row" :class="{ muted: !r.ready }">
        <span class="ps-dot" :style="{ background: r.color }"></span>
        <span class="ps-title">{{ r.num }} {{ r.title }}</span>
        <span class="ps-count">{{ r.ready ? r.done + '/' + r.total : '编写中' }}</span>
      </div>
    </div>
    <p class="ps-note">进度保存在本机浏览器里，换设备不会同步。</p>
  </section>
</template>

<style scoped>
.ps {
  padding: 20px 22px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  background: var(--vp-c-bg);
}
.ps-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}
.ps-eyebrow {
  font-size: 12px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--vp-c-text-3);
}
.ps-num {
  font-size: 26px;
  font-weight: 700;
  color: var(--vp-c-text-1);
  font-variant-numeric: tabular-nums;
}
.ps-num span {
  font-size: 14px;
  font-weight: 500;
  color: var(--vp-c-text-3);
}
.ps-pct {
  font-size: 18px;
  font-weight: 700;
  color: var(--vp-c-brand-1);
  font-variant-numeric: tabular-nums;
}
.ps-bar {
  height: 6px;
  border-radius: 3px;
  background: var(--vp-c-divider);
  overflow: hidden;
  margin: 12px 0 14px;
}
.ps-bar span {
  display: block;
  height: 100%;
  background: var(--vp-c-brand-1);
  transition: width 0.3s ease;
}
.ps-rows {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 6px 14px;
}
.ps-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--vp-c-text-2);
}
.ps-row.muted {
  opacity: 0.6;
}
.ps-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}
.ps-title {
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.ps-count {
  margin-left: auto;
  font-variant-numeric: tabular-nums;
  color: var(--vp-c-text-3);
}
.ps-note {
  margin: 14px 0 0;
  font-size: 12px;
  color: var(--vp-c-text-3);
}
</style>
