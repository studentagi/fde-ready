import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'

const BASE = '/fde-ready/'

// Markdown 里手写的 HTML 链接（href="/learn/..."）不会被 VitePress 自动加 base，这里统一补上
function prefixHtmlBase(md: any) {
  const fix = (s: string) => s.replace(/\b(href|src)="\/(?!\/)/g, `$1="${BASE}`)
  md.core.ruler.after('inline', 'fde-base', (state: any) => {
    for (const t of state.tokens) {
      if (t.type === 'html_block' || t.type === 'html_inline') t.content = fix(t.content)
    }
  })
}

export default withMermaid(
  defineConfig({
    lang: 'zh-CN',
    base: BASE,
    title: 'FDE.ready',
    description:
      'FDE 六段链路学习站：需求 → 数据 → Agent → 评测 → 部署 → 复用与移交。六段里只有第三段是调模型，其余五段都是工程。',
    head: [['link', { rel: 'icon', href: '/fde-ready/favicon.svg' }]],
    cleanUrls: true,
    markdown: {
      config: prefixHtmlBase,
    },
    themeConfig: {
      siteTitle: 'FDE.ready',
      nav: [
        { text: '学习', link: '/learn/' },
        { text: '基础轨', link: '/foundations/' },
        { text: '关于', link: '/about' },
      ],
      sidebar: {
        '/learn/': [
          {
            text: '学习总览',
            items: [
              { text: '六段链路 · 怎么学', link: '/learn/' },
              { text: '案例档案 · 私域复购 Agent', link: '/learn/case-file' },
            ],
          },
          {
            text: '00 进场',
            collapsed: false,
            items: [
              { text: '总览', link: '/learn/00/' },
              { text: '四道关', link: '/learn/00/gates' },
              { text: '选场景 · 找盟友', link: '/learn/00/selection' },
              { text: 'Lab · 场景打分', link: '/learn/00/lab' },
              { text: '常见坑', link: '/learn/00/pitfalls' },
              { text: '学完能做到', link: '/learn/00/checklist' },
              { text: '延伸资源', link: '/learn/00/resources' },
            ],
          },
          {
            text: '01 需求',
            collapsed: true,
            items: [
              { text: '总览', link: '/learn/01/' },
              { text: '使用者与场景', link: '/learn/01/user' },
              { text: '先重设计，再自动化', link: '/learn/01/redesign' },
              { text: '现状基线', link: '/learn/01/baseline' },
              { text: '指标与验收标准', link: '/learn/01/metrics' },
              { text: '验收用例先行', link: '/learn/01/cases' },
              { text: '可行性与企业约束', link: '/learn/01/feasibility' },
              { text: '成本与 ROI', link: '/learn/01/roi' },
              { text: 'Lab · 需求卡 + 访谈', link: '/learn/01/lab' },
              { text: '常见坑', link: '/learn/01/pitfalls' },
              { text: '学完能做到', link: '/learn/01/checklist' },
              { text: '延伸资源', link: '/learn/01/resources' },
            ],
          },
          {
            text: '02 数据',
            collapsed: true,
            items: [
              { text: '总览', link: '/learn/02/' },
              { text: '数据清单与契约', link: '/learn/02/inventory' },
              { text: '身份打通 OneID', link: '/learn/02/oneid' },
              { text: '口径对齐与标签', link: '/learn/02/tags' },
              { text: '知识库构建', link: '/learn/02/knowledge-base' },
              { text: '数据就绪度', link: '/learn/02/readiness' },
              { text: '接真实系统', link: '/learn/02/connect' },
              { text: '质量与合规', link: '/learn/02/quality-compliance' },
              { text: 'Lab · 用户 360 + 知识库 + 数据库', link: '/learn/02/lab' },
              { text: '常见坑', link: '/learn/02/pitfalls' },
              { text: '学完能做到', link: '/learn/02/checklist' },
              { text: '延伸资源', link: '/learn/02/resources' },
            ],
          },
          {
            text: '03 Agent',
            collapsed: true,
            items: [
              { text: '总览', link: '/learn/03/' },
              { text: '工作流还是 Agent', link: '/learn/03/control-flow' },
              { text: 'Agent 循环与停止条件', link: '/learn/03/agent-loop' },
              { text: '上下文：一次调用看什么', link: '/learn/03/context' },
              { text: '上下文：跨几十步不撑爆', link: '/learn/03/context-long' },
              { text: '工具设计', link: '/learn/03/tools' },
              { text: '记忆', link: '/learn/03/memory' },
              { text: '多 Agent 与长任务', link: '/learn/03/multi-agent' },
              { text: '护栏与审批', link: '/learn/03/guardrails' },
              { text: '模型选型', link: '/learn/03/model-selection' },
              { text: 'Lab · 工作流 + Agent + 手写循环 + LangGraph', link: '/learn/03/lab' },
              { text: '常见坑', link: '/learn/03/pitfalls' },
              { text: '学完能做到', link: '/learn/03/checklist' },
              { text: '延伸资源', link: '/learn/03/resources' },
            ],
          },
          {
            text: '04 评测',
            collapsed: true,
            items: [
              { text: '总览', link: '/learn/04/' },
              { text: '从用例到评测集', link: '/learn/04/eval-set' },
              { text: '三类判分器', link: '/learn/04/graders' },
              { text: '跑几次才算数', link: '/learn/04/consistency' },
              { text: '指标与阈值', link: '/learn/04/metrics' },
              { text: '轨迹评测', link: '/learn/04/trajectory' },
              { text: '失败归因', link: '/learn/04/attribution' },
              { text: '评测进流程', link: '/learn/04/gating' },
              { text: '上线之后', link: '/learn/04/online' },
              { text: 'Lab · 评测集 + pass^k + 门禁', link: '/learn/04/lab' },
              { text: '常见坑', link: '/learn/04/pitfalls' },
              { text: '学完能做到', link: '/learn/04/checklist' },
              { text: '延伸资源', link: '/learn/04/resources' },
            ],
          },
          {
            text: '05 部署',
            collapsed: true,
            items: [
              { text: '总览', link: '/learn/05/' },
              { text: '部署在哪、怎么跑', link: '/learn/05/deploy-options' },
              { text: '把 Agent 封装成服务', link: '/learn/05/service' },
              { text: '配置与密钥', link: '/learn/05/config' },
              { text: '日志与可观测', link: '/learn/05/observability' },
              { text: '安全评审与合规', link: '/learn/05/security' },
              { text: '灰度、回滚与上线自测', link: '/learn/05/rollout' },
              { text: '上线第一周', link: '/learn/05/first-week' },
              { text: '模型部署', link: '/learn/05/model-deploy' },
              { text: 'Lab · 容器化 + 调度服务 + 回调 mock', link: '/learn/05/lab' },
              { text: '常见坑', link: '/learn/05/pitfalls' },
              { text: '学完能做到', link: '/learn/05/checklist' },
              { text: '延伸资源', link: '/learn/05/resources' },
            ],
          },
          {
            text: '06 复用与移交',
            collapsed: true,
            items: [
              { text: '总览', link: '/learn/06/' },
              { text: '第一天就定退出标准', link: '/learn/06/exit-criteria' },
              { text: '什么值得复用，什么时候抽', link: '/learn/06/reuse' },
              { text: '把工具封装成 MCP server', link: '/learn/06/mcp-server' },
              { text: 'Skill：把流程知识写成文件', link: '/learn/06/skills' },
              { text: '评测集模板化', link: '/learn/06/eval-template' },
              { text: '交接材料：runbook 与架构文档', link: '/learn/06/handover-docs' },
              { text: '知识转移怎么做才算数', link: '/learn/06/knowledge-transfer' },
              { text: 'Lab · MCP server + Skill + runbook 演练', link: '/learn/06/lab' },
              { text: '常见坑', link: '/learn/06/pitfalls' },
              { text: '学完能做到', link: '/learn/06/checklist' },
              { text: '延伸资源', link: '/learn/06/resources' },
            ],
          },
        ],
        '/foundations/': [
          {
            text: '基础轨',
            items: [
              { text: '总览', link: '/foundations/' },
              { text: '数据底座全景', link: '/foundations/data-foundation' },
              { text: '数仓分层与主数据', link: '/foundations/warehouse-layers' },
              { text: 'MCP 是什么', link: '/foundations/mcp' },
              { text: 'Agent 框架与部署方式', link: '/foundations/agent-frameworks' },
              { text: 'Harness 是什么', link: '/foundations/harness' },
            ],
          },
        ],
      },
      search: { provider: 'local' },
      outline: [2, 3],
      docFooter: { prev: '上一页', next: '下一页' },
      lastUpdated: { text: '更新于' },
      darkModeSwitchLabel: '深色',
      sidebarMenuLabel: '学习目录',
      footer: {
        message: 'FDE.ready · 一条六段链路，五段工程，一段调模型。',
        copyright: '内容持续更新中 · 问题请用页面底部「问老师」',
      },
    },
    vite: {
      optimizeDeps: {
        // mermaid 内部依赖 fastdom 为 UMD，必须预构建，否则开发环境报“不提供 default 导出”
        include: ['mermaid'],
      },
    },
    mermaid: {
      // 图表主题：浅色、与站点强调色一致
      theme: 'base',
      themeVariables: {
        primaryColor: '#eef2ff',
        primaryTextColor: '#1c1c1e',
        primaryBorderColor: '#1d4ed8',
        lineColor: '#8a8a94',
        secondaryColor: '#f6f5f0',
        tertiaryColor: '#fbfaf7',
        fontFamily:
          "'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans SC',sans-serif",
        fontSize: '14px',
      },
      flowchart: { curve: 'basis', padding: 14, nodeSpacing: 30, rankSpacing: 50 },
    },
  }),
)
