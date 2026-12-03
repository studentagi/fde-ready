<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  items: string
  title?: string
}>()

const list = computed(() => {
  try {
    return JSON.parse(props.items) as { q: string; a: string }[]
  } catch {
    return []
  }
})
</script>

<template>
  <section class="faq">
    <h3 class="faq-title">{{ title || '别人会问什么' }}</h3>
    <details v-for="(it, i) in list" :key="i" class="faq-item">
      <summary>
        <span class="faq-q">Q. {{ it.q }}</span>
        <span class="faq-icon" aria-hidden="true"></span>
      </summary>
      <div class="faq-a" v-html="it.a"></div>
    </details>
  </section>
</template>

<style scoped>
.faq {
  margin-top: 36px;
  padding-top: 20px;
  border-top: 1px dashed var(--vp-c-divider);
}
.faq-title {
  margin: 0 0 10px;
  font-size: 16px;
  font-weight: 700;
  border: none;
}
.faq-item {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  margin-bottom: 8px;
  overflow: hidden;
}
.faq-item summary {
  list-style: none;
  cursor: pointer;
  padding: 12px 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  font-weight: 500;
  color: var(--vp-c-text-1);
}
.faq-item summary::-webkit-details-marker {
  display: none;
}
.faq-icon {
  position: relative;
  width: 14px;
  height: 14px;
  flex: 0 0 auto;
}
.faq-icon::before,
.faq-icon::after {
  content: '';
  position: absolute;
  background: var(--vp-c-text-3);
  transition: transform 0.2s;
}
.faq-icon::before {
  left: 0;
  top: 6px;
  width: 14px;
  height: 2px;
}
.faq-icon::after {
  left: 6px;
  top: 0;
  width: 2px;
  height: 14px;
}
.faq-item[open] .faq-icon::after {
  transform: scaleY(0);
}
.faq-a {
  padding: 0 14px 14px;
  color: var(--vp-c-text-2);
  font-size: 15px;
  line-height: 1.7;
}
.faq-a :deep(code) {
  font-size: 0.9em;
}
</style>
