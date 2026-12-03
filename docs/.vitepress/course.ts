// 课程结构常量：六段链路的元信息与每段可勾选的学习项总数（用于进度统计）
export interface Stage {
  key: string
  num: string
  title: string
  short: string
  desc: string
  link: string
  ready: boolean
  total: number
  color: string
}

export const stages: Stage[] = [
  {
    key: 's00',
    num: '00',
    title: '进场',
    short: 'FDE 是什么、四道关、选场景、找盟友',
    desc: '动手之前先判断：什么项目该做、会卡在哪、该找谁。用一个矩阵选出第一个场景。',
    link: '/learn/00/',
    ready: true,
    total: 7,
    color: '#b45309',
  },
  {
    key: 's01',
    num: '01',
    title: '需求',
    short: '使用者、流程重设计、基线、验收标准、约束、ROI',
    desc: '搞清楚谁在用、流程该怎么改、痛点能量化成什么数字，并先写出验收标准。',
    link: '/learn/01/',
    ready: true,
    total: 12,
    color: '#2563eb',
  },
  {
    key: 's02',
    num: '02',
    title: '数据',
    short: '从哪个系统取、口径是什么、质量够不够',
    desc: '盘点数据源、对齐口径、清洗成可用的知识库与用户标签表。',
    link: '/learn/02/',
    ready: true,
    total: 12,
    color: '#0f766e',
  },
  {
    key: 's03',
    num: '03',
    title: 'Agent',
    short: '控制流、循环、上下文、工具、记忆、护栏、选模型',
    desc: '触达用工作流、诊断用 Agent：循环与停止条件、上下文工程、工具设计、记忆、多 Agent、人工审批、模型选型。',
    link: '/learn/03/',
    ready: true,
    total: 13,
    color: '#7c3aed',
  },
  {
    key: 's04',
    num: '04',
    title: '评测',
    short: '评测贯穿全程：出题、判分、门禁、归因',
    desc: '用例变评测集、三类判分器、pass^k、轨迹评测、失败归因、门禁与线上回灌。',
    link: '/learn/04/',
    ready: true,
    total: 12,
    color: '#0891b2',
  },
  {
    key: 's05',
    num: '05',
    title: '部署',
    short: '位置、形态、服务、配置、日志、评审、灰度、模型部署',
    desc: '部署位置与形态、接口契约、配置与密钥、日志与告警、安全评审、灰度与回滚、上线第一周、模型私有化。',
    link: '/learn/05/',
    ready: true,
    total: 12,
    color: '#0284c7',
  },
  {
    key: 's06',
    num: '06',
    title: '复用与移交',
    short: '退出标准、四类资产、MCP server、Skill、评测模板、runbook、知识转移',
    desc: '第一天定退出标准；四类可复用资产（连接器、Skill、提示词与规则库、评测集模板）；runbook 与架构文档；让维护人独立做一次才算交接完成。',
    link: '/learn/06/',
    ready: true,
    total: 11,
    color: '#4f46e5',
  },
]

export const STORAGE_KEY = 'fde-ready-progress'

export function getAll(): Record<string, boolean> {
  if (typeof window === 'undefined') return {}
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}')
  } catch {
    return {}
  }
}

export function setDone(id: string, val: boolean) {
  if (typeof window === 'undefined') return
  const all = getAll()
  if (val) all[id] = true
  else delete all[id]
  localStorage.setItem(STORAGE_KEY, JSON.stringify(all))
  window.dispatchEvent(new CustomEvent('fde-progress'))
}

export function isDone(id: string): boolean {
  return !!getAll()[id]
}

export function countPrefix(prefix: string): number {
  const all = getAll()
  return Object.keys(all).filter((k) => k.startsWith(prefix + ':') && all[k]).length
}

export function totalAll(): number {
  return stages.reduce((s, x) => s + x.total, 0)
}

export function doneAll(): number {
  return stages.reduce((s, x) => s + countPrefix(x.key), 0)
}
