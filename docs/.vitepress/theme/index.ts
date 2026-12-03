import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import Layout from './Layout.vue'
import ChainMap from './components/ChainMap.vue'
import Check from './components/Check.vue'
import Faq from './components/Faq.vue'
import ProgressSummary from './components/ProgressSummary.vue'
import AskTeacher from './components/AskTeacher.vue'
import './styles/custom.css'

export default {
  extends: DefaultTheme,
  Layout,
  enhanceApp({ app }) {
    app.component('ChainMap', ChainMap)
    app.component('Check', Check)
    app.component('Faq', Faq)
    app.component('ProgressSummary', ProgressSummary)
    app.component('AskTeacher', AskTeacher)
  },
} satisfies Theme
