<script setup lang="ts">
import { withBase } from 'vitepress'
import { stages } from '../../course'

const brief: Record<string, string> = {
  s00: '选场景，找盟友',
  s01: '重设计流程，定验收',
  s02: '口径与数据质量',
  s03: '工具、记忆、护栏',
  s04: '出题、判分、门禁',
  s05: '灰度、日志、调度',
  s06: '资产与 runbook',
}
</script>

<template>
  <div class="chain">
    <a
      v-for="s in stages"
      :key="s.key"
      :href="withBase(s.link)"
      class="tile"
      :style="{ '--c': s.color }"
    >
      <span class="num">{{ s.num }}</span>
      <span class="title">{{ s.title }}</span>
      <span class="brief">{{ brief[s.key] }}</span>
    </a>
  </div>
</template>

<style scoped>
.chain {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 12px;
}
.tile {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 18px 16px 16px;
  border: 1px solid var(--vp-c-divider);
  border-top: 3px solid var(--c);
  border-radius: 10px;
  background: var(--vp-c-bg);
  color: inherit;
  text-decoration: none;
  transition: transform 0.15s, border-color 0.15s, box-shadow 0.15s;
}
.tile:hover {
  transform: translateY(-2px);
  border-color: var(--c);
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.06);
}
.tile .num {
  font-family: var(--vp-font-family-mono);
  font-size: 12px;
  font-weight: 600;
  color: var(--c);
}
.tile .title {
  font-size: 17px;
  font-weight: 700;
  color: var(--vp-c-text-1);
  line-height: 1.3;
}
.tile .brief {
  font-size: 12.5px;
  line-height: 1.5;
  color: var(--vp-c-text-3);
}
@media (max-width: 1100px) {
  .chain {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}
@media (max-width: 640px) {
  .chain {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }
  .tile {
    padding: 14px 12px 12px;
  }
  .tile .title {
    font-size: 15px;
  }
}
</style>
