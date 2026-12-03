<script setup lang="ts">
import { ref } from 'vue'
import { isDone, setDone } from '../../course'

const props = defineProps<{
  id: string
  label: string
}>()

const done = ref(isDone(props.id))

function toggle() {
  done.value = !done.value
  setDone(props.id, done.value)
}
</script>

<template>
  <button type="button" class="check" :class="{ done }" @click="toggle">
    <span class="check-box" aria-hidden="true">
      <svg v-if="done" width="12" height="12" viewBox="0 0 12 12" fill="none">
        <path d="M2 6.5l2.6 2.5L10 3.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
    </span>
    <span class="check-label">{{ label }}</span>
    <span class="check-state">{{ done ? '已完成' : '标记完成' }}</span>
  </button>
</template>

<style scoped>
.check {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  margin: 8px 0;
  padding: 8px 12px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  font-size: 14px;
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
}
.check:hover {
  border-color: var(--vp-c-brand-1);
}
.check-box {
  width: 18px;
  height: 18px;
  border-radius: 4px;
  border: 1.5px solid var(--vp-c-text-3);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex: 0 0 auto;
}
.check.done {
  border-color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
}
.check.done .check-box {
  background: var(--vp-c-brand-1);
  border-color: var(--vp-c-brand-1);
}
.check-label {
  font-weight: 600;
}
.check-state {
  font-size: 12px;
  color: var(--vp-c-text-3);
  margin-left: 4px;
}
</style>
