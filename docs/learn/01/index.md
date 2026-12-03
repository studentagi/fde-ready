---
title: 01 需求
---

<p class="lead">进场时选定了场景，这一段把它写成需求卡。FDE 要回答的不是“用哪个模型”，而是<strong>谁在用、流程该怎么改、痛点能量化成什么数字、公司让不让做</strong>。这一段结束时，你手里应该有一页纸：使用者、目标流程、现状基线、三条验收标准、十五条验收用例。后面五段都靠这页纸对齐。</p>

<div class="meta-row">
  <span>⏱ 建议课时 <b>4–5 小时</b></span>
  <span>🧩 知识卡 <b>7 张</b></span>
  <span>🧪 Lab <b>1 个</b></span>
  <span>📦 产出 <b>需求卡 + 验收用例表 + 成本表</b></span>
</div>

## 这段在干什么

| 项目 | 内容 |
|---|---|
| FDE 的角色 | 翻译者 + 流程设计者：把运营的口头抱怨翻译成可验收的数字，把旧流程改成 AI 时代的流程 |
| 输入 | 进场段的场景打分表和关键人地图、使用者的日常流程、现有系统的数据、老板的期待 |
| 产出物 | 目标流程图、需求卡（一页）、验收标准（三条）、验收用例（15 条） |
| 常见误解 | “需求就是功能清单”——功能是解法，需求是问题 |

六段里这一段最容易被跳过，也最常导致项目失败。验收标准没写清，到评测那一步就没法出题，只能凭感觉说"还行"。

```mermaid
flowchart LR
    A["跟岗半天<br/>还原使用者的一天"] --> B["重设计流程<br/>消除 · 自动化 · 增强 · 重排"]
    B --> C["数据可行性快查<br/>企业约束清单"]
    C --> D["测三个量<br/>写清口径"]
    D --> E["三层指标<br/>固定句式写验收标准"]
    E --> F["场景矩阵<br/>15 条验收用例"]
    F --> G["算一遍账<br/>单次成本与月 ROI"]
    G --> H["三类角色<br/>各签一条"]
    H -->|需求卡| I[数据段]
```

## 模块导航

<div class="module-grid">
  <a href="/learn/01/user"><span class="m-kicker">知识卡 01</span><span class="m-title">使用者与场景</span></a>
  <a href="/learn/01/redesign"><span class="m-kicker">知识卡 02</span><span class="m-title">先重设计，再自动化</span></a>
  <a href="/learn/01/baseline"><span class="m-kicker">知识卡 03</span><span class="m-title">现状基线</span></a>
  <a href="/learn/01/metrics"><span class="m-kicker">知识卡 04</span><span class="m-title">指标与验收标准</span></a>
  <a href="/learn/01/cases"><span class="m-kicker">知识卡 05</span><span class="m-title">验收用例先行</span></a>
  <a href="/learn/01/feasibility"><span class="m-kicker">知识卡 06</span><span class="m-title">可行性与企业约束</span></a>
  <a href="/learn/01/roi"><span class="m-kicker">知识卡 07</span><span class="m-title">成本与 ROI</span></a>
  <a href="/learn/01/lab"><span class="m-kicker">Lab 01</span><span class="m-title">写需求卡</span></a>
  <a href="/learn/01/pitfalls"><span class="m-kicker">经验</span><span class="m-title">常见坑</span></a>
  <a href="/learn/01/checklist"><span class="m-kicker">验收</span><span class="m-title">学完能做到</span></a>
  <a href="/learn/01/resources"><span class="m-kicker">延伸</span><span class="m-title">资源</span></a>
</div>

## 放到案例里

私域复购运营 Agent 的需求方有三个人：

- **小林**，私域运营专员，每天花两小时导表、筛人、发消息——她是使用者
- **运营负责人**，关心复购率和触达效率——她是受益者
- **老板**，关心这套东西值不值每月的模型费用——他是决策者

需求卡要同时回答这三个人的问题。但记住：**Agent 是做给小林用的，不是做给老板看的**。老板看的那个数字，是小林用得顺手之后的副产品。

## 这段的工具链

这一段几乎不需要工具，需要的是腿和耳朵：

- 跟岗计时（秒表或表格即可）
- 一页文档（飞书文档 / Notion / 纸都行）
- 一张用例表（表格软件）

::: tip 为什么刻意不用工具
需求阶段最大的风险是“用工具代替理解”。先用最朴素的方式把问题写清楚，再谈自动。
:::

<Check id="s01:00" label="读完需求阶段总览，理解 FDE 在需求阶段的角色" />
