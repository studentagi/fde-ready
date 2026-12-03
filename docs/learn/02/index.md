---
title: 02 数据
---

<p class="lead">做好 Agent 的数据工作，不等于建一个数仓，难的是<strong>让 Agent 能可靠地拿到它需要的每一条事实</strong>。需求阶段每条验收用例的"输入"一栏都提到数据，这一段要做的就是从各个系统把这些数据拿出来、对齐口径，变成 Agent 能直接调用的两张表。</p>

::: tip 想先看全局
这一段只讲“一个项目要的数据”。企业数据体系整体长什么样、公司有数仓或中台时该接哪一层、数仓的 ODS / DWD / DWS 是什么，放在基础轨：[数据底座全景](/foundations/data-foundation)、[数仓分层与主数据](/foundations/warehouse-layers)。
:::

<div class="meta-row">
  <span>⏱ 建议课时 <b>5–7 小时</b></span>
  <span>🧩 知识卡 <b>7 张</b></span>
  <span>🧪 Lab <b>1 个（三部分）</b></span>
  <span>📦 产出 <b>用户 360 表 + 知识库 + 接入方案 + 质量报告 + 就绪度清单</b></span>
</div>

## 这段在干什么

| 项目 | 内容 |
|---|---|
| FDE 的角色 | 翻译员 + 接线员：把业务口径翻译成可执行的查询，把散在各系统的数据接到 Agent 能调用的地方 |
| 输入 | 需求阶段的验收用例（它们的"输入"列就是数据需求）、各业务系统的访问权限 |
| 产出物 | 用户 360 标签表、知识库、数据清单与契约、接入方案、质量报告、数据就绪度清单 |
| 常见误解 | "数据是数据组的事"——数据组给你表，但 Agent 需要什么口径、多新的数据、什么权限，只有做 Agent 的人知道 |

## 三条数据线

```mermaid
flowchart TB
    S["真实系统<br/>业务库 · HTTP API · 平台存档 · 协作工具"] -->|只读账号 · 定时同步 · 字段校验| A["结构化数据<br/>用户 · 订单 · 行为 · 工单"]
    S -.-> C["非结构化数据<br/>商品手册 · 活动规则 · 话术规范"]
    A -->|身份打通 + 标签计算| B["用户 360 标签表"]
    C -->|分块 · 索引 · 重排| D["知识库"]
    B --> E["Agent 段的工具<br/>查画像 · 查订单 · 算券"]
    D --> F["Agent 段的检索<br/>按需取规则和商品信息"]
    Q["质量与合规<br/>四类检查 · PIPL · 权限审批"] -. 通过才能上线 .-> B
    Q -.-> D
    G["数据就绪度<br/>权限 · 时效 · 契约"] -. 决定能否上线 .-> E
    G -.-> F
```

最上面是卡 6（接真实系统），中间三条线对应卡 1–3（数据清单、身份打通、口径与标签）和卡 4（知识库），下方横着的是卡 7（质量与合规）和卡 5（就绪度）。

## 模块导航

<div class="module-grid">
  <a href="/learn/02/inventory"><span class="m-kicker">知识卡 01</span><span class="m-title">数据清单与契约</span></a>
  <a href="/learn/02/oneid"><span class="m-kicker">知识卡 02</span><span class="m-title">身份打通 OneID</span></a>
  <a href="/learn/02/tags"><span class="m-kicker">知识卡 03</span><span class="m-title">口径对齐与标签</span></a>
  <a href="/learn/02/knowledge-base"><span class="m-kicker">知识卡 04</span><span class="m-title">知识库构建</span></a>
  <a href="/learn/02/readiness"><span class="m-kicker">知识卡 05</span><span class="m-title">数据就绪度</span></a>
  <a href="/learn/02/connect"><span class="m-kicker">知识卡 06</span><span class="m-title">接真实系统</span></a>
  <a href="/learn/02/quality-compliance"><span class="m-kicker">知识卡 07</span><span class="m-title">质量与合规</span></a>
  <a href="/learn/02/lab"><span class="m-kicker">Lab 02</span><span class="m-title">用户 360 + 知识库</span></a>
  <a href="/learn/02/pitfalls"><span class="m-kicker">经验</span><span class="m-title">常见坑</span></a>
  <a href="/learn/02/checklist"><span class="m-kicker">验收</span><span class="m-title">学完能做到</span></a>
  <a href="/learn/02/resources"><span class="m-kicker">延伸</span><span class="m-title">资源</span></a>
</div>

## 放到案例里

把需求阶段 15 条验收用例的"输入"列拆开，会得到这样一张数据需求：

| 用例里提到的输入 | 来自哪个系统 | 数据形态 | Agent 什么时候需要 |
|---|---|---|---|
| 30 天未下单、45 天未下单 | 订单系统 | 结构化，按订单行 | 生成话术前 |
| 高价值、历史偏好"敏感肌" | 订单系统 + 会员系统 | 需要计算成标签 | 生成话术前 |
| 7 天内投诉记录 | 客服工单系统 | 结构化，按工单 | **触达前拦截** |
| 免打扰名单 | 企微运营后台 | 一张名单表 | **触达前拦截** |
| 当日发券总额 | 券系统 | 结构化，需实时 | 发券建议前 |
| 20 元券、10 元券、限领 1 张 | 活动规则文档 | **非结构化，Word/PDF** | 生成话术时检索 |
| 商品卖点、适合人群 | 商品手册 | 非结构化 | 生成话术时检索 |
| 80 字、禁用词、退订提示 | 话术规范 | 非结构化 | 生成话术时约束 |

前五行是结构化数据，走左边那条线；后三行走知识库。注意最后一列——有的数据在"触达前"必须实时拿到，这决定了卡 1 里访问方式的选择。

## 这段的工具链

- **Python（pandas）或 SQL**：做身份映射和标签计算，Lab 两种都给
- **Dify 知识库**：导入文档、设置分段与索引、做召回测试（数据阶段起开始用到你本地的 Dify）
- **表格软件**：数据清单、契约、就绪度清单都是一页表格，不需要额外工具
- **一个向量模型**：Dify 知识库用"高质量"索引时需要，火山方舟、硅基流动、Ollama 本地都可以

<Check id="s02:00" label="读完数据阶段总览，理解三条数据线各管什么" />
