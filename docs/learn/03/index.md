---
title: 03 Agent
---

<p class="lead">把需求段的用例和动作等级、数据段的两张表，搭成一个能跑、能审、能追的 Agent。同一家公司两个场景：<strong>触达建议用工作流，诊断挽回用 Agent</strong>，九张卡围着它们展开。这是六段里唯一“调模型”的一段，但九张卡里只有三张半在讲模型，其余仍是工程。</p>

<div class="meta-row">
  <span>⏱ 建议课时 <b>7–8 小时</b></span>
  <span>🧩 知识卡 <b>9 张</b></span>
  <span>🧪 Lab <b>1 个（四部分）</b></span>
  <span>📦 产出 <b>两个 Dify 应用 + 系统提示词 + 运行轨迹 + 策略对比表 + 首轮通过表</b></span>
</div>

## 这段在干什么

| 项目 | 内容 |
|---|---|
| FDE 的角色 | 控制流的设计者：决定哪一步归代码、哪一步归模型、哪一步归人，再决定什么时候让模型自己掌舵 |
| 输入 | 需求卡（15 条用例 + 动作等级 + 审批规则）、`user_360.csv`、知识库、拦截名单、单次成本上限 |
| 产出物 | 触达工作流 DSL、诊断 Agent DSL、工具清单、系统提示词、三份运行轨迹、策略对比表、首轮通过表 |
| 常见误解 | “Agent 段就是写提示词”——提示词只是九张卡里的一张 |

```mermaid
flowchart LR
    A["先定控制流<br/>工作流还是 Agent"] --> B["Agent 循环<br/>想 · 做 · 看 · 四个刹车"]
    B --> C["上下文<br/>一次调用 / 跨几十步"]
    C --> D["工具设计<br/>按动作等级暴露"]
    D --> E["记忆<br/>跨运行留下什么"]
    E --> F["多 Agent 与长任务"]
    F --> G["护栏与审批<br/>三层防御 + 四道护栏"]
    G -->|轨迹 + 通过表| H[评测段]
```

| # | 卡 | 一句话 |
|---|---|---|
| 01 | [工作流还是 Agent：先定控制流](/learn/03/control-flow) | 三个问题判断该用哪种；两个场景并排 |
| 02 | [Agent 循环与停止条件](/learn/03/agent-loop) | 想 → 做 → 看；ReAct 与 Function Calling；四个刹车 |
| 03 | [上下文工程：一次调用看什么](/learn/03/context) | 五个部分；结构化优先；规则来自用例 |
| 04 | [上下文工程：跨几十步不撑爆](/learn/03/context-long) | 压缩、结构化笔记、按需加载、子 Agent 隔离 |
| 05 | [工具设计](/learn/03/tools) | 五个只读工具；五条设计实践；MCP 与 Skills |
| 06 | [记忆](/learn/03/memory) | 工作记忆、用户记忆、组织记忆；系统写而不是模型写 |
| 07 | [多 Agent 与长任务](/learn/03/multi-agent) | 拆的三个理由；编排者-工作者；长任务四条做法 |
| 08 | [护栏与审批](/learn/03/guardrails) | 硬约束用代码；三层防御；Agent 的四道护栏；审批界面 |
| 09 | [模型选型](/learn/03/model-selection) | 用评测集选，不用榜单选；分层用模型；什么时候必须私有化 |

## Lab 与其余模块

[Lab 03](/learn/03/lab) 四部分：A 在 Dify 用 Workflow 搭触达建议；B 用 Agent 节点搭诊断 Agent，三个用户、两种策略各跑一遍；C 选做，一百行 Python 手写同一个循环；D 选做，用 LangGraph 把同一个循环写成状态图，顺带看清 LangGraph、Agents SDK 和 Dify 的概念对照（见基础轨[Agent 框架与部署方式](/foundations/agent-frameworks)、[Harness 是什么](/foundations/harness)）。然后是 [常见坑](/learn/03/pitfalls)、[学完能做到](/learn/03/checklist)、[延伸资源](/learn/03/resources)。

## 现在能做的准备

- 把需求段用例里的“禁止”类挑出来，它们是系统提示里的规则，也是代码节点的过滤条件
- Dify 里先接一个国产模型把 Lab 跑起来；正式用哪个，按卡 09 用评测集比过再定
- 回看数据段 Lab 的 `user_360.csv`，它是工具“查画像”的数据源
