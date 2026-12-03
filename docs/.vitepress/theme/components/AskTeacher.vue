<script setup lang="ts">
import { useData } from 'vitepress'
import { computed, ref } from 'vue'
import { askUrl, askNote } from '../../ask'

const { path, title } = useData()
const copied = ref(false)

const isPlaceholder = computed(() => askUrl.includes('PLACEHOLDER'))
const pageTitle = computed(() => title.value || path.value)

async function openForm(e: Event) {
  // 表单第一题是「页面标题」，先把当前标题复制进剪贴板，粘贴即可
  try {
    await navigator.clipboard.writeText(pageTitle.value)
    copied.value = true
  } catch {
    copied.value = false
  }
}
</script>

<template>
  <aside class="ask">
    <div class="ask-text">
      <div class="ask-title">这段没讲清？问老师</div>
      <div class="ask-desc">
        {{ askNote }}表单第一题要填「页面标题」，点按钮会把当前标题复制到剪贴板，粘过去就行。
      </div>
    </div>
    <a
      v-if="!isPlaceholder"
      class="ask-btn"
      :href="askUrl"
      target="_blank"
      rel="noopener"
      @click="openForm"
    >去提问</a>
    <span v-else class="ask-btn disabled" title="飞书表单创建后启用">提问入口即将开放</span>
  </aside>
</template>

<style scoped>
.ask {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-top: 40px;
  padding: 16px 18px;
  border: 1px solid var(--vp-c-brand-soft);
  background: var(--vp-c-brand-soft);
  border-radius: 10px;
}
.ask-title {
  font-weight: 700;
  color: var(--vp-c-text-1);
}
.ask-desc {
  font-size: 13px;
  color: var(--vp-c-text-2);
  margin-top: 2px;
}
.ask-btn {
  flex: 0 0 auto;
  padding: 8px 16px;
  border-radius: 8px;
  background: var(--vp-c-brand-1);
  color: #fff;
  font-weight: 600;
  font-size: 14px;
  transition: background 0.15s;
}
.ask-btn:hover {
  background: var(--vp-c-brand-2);
}
.ask-btn.disabled {
  background: var(--vp-c-divider);
  color: var(--vp-c-text-3);
  cursor: not-allowed;
}
@media (max-width: 640px) {
  .ask {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
