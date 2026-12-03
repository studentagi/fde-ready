<script setup lang="ts">
import DefaultTheme from 'vitepress/theme'
import AskTeacher from './components/AskTeacher.vue'

const { Layout } = DefaultTheme
</script>

<template>
  <Layout>
    <template #doc-footer-before>
      <AskTeacher />
    </template>
  </Layout>
</template>
