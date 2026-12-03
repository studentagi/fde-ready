---
title: 基础轨
---

<p class="lead">给基础薄弱的人补课用，不占主干。遇到“看不懂某张知识卡”时回来补，不需要按顺序学完。</p>

## 怎么用

六段链路是纵向的，基础轨是横向的。每页控制在 15 分钟内，结尾有一个几分钟的练习。主线里提到但不展开的概念，会链接到这里。

## 已上线

| 页面 | 讲什么 | 服务于哪段 |
|---|---|---|
| [数据底座全景](/foundations/data-foundation) | 企业数据体系的五层；“数据中台”为什么大部分没做成；有底座接哪里、没底座建什么 | 02 数据 · 00 进场 |
| [数仓分层与主数据](/foundations/warehouse-layers) | ODS / DWD / DWS / ADS 各装什么；事实表与维度表；主数据和 OneID | 02 数据 |
| [MCP 是什么](/foundations/mcp) | Agent 和企业系统之间的标准插头；三条红线；什么时候不用它 | 02 数据 · 03 Agent · 06 复用 |
| [Agent 框架与部署方式](/foundations/agent-frameworks) | LangGraph、OpenAI Agents SDK、Claude Agent SDK、Dify 的概念对照表；框架 × 部署方式矩阵；什么时候离开 Dify 写代码 | 03 Agent · 05 部署 · 求职 |
| [Harness 是什么](/foundations/harness) | Agent = 模型 + harness；harness 的七个子系统；开源 harness 一览；业界怎么分工 | 03 Agent |

## 编写中

| 模块 | 覆盖 | 服务于哪段 |
|---|---|---|
| LLM 基础 | Token、上下文窗口、温度、为什么会产生幻觉 | 03 Agent |
| Prompt 工程 | 指令结构、Few-shot、输出格式约束 | 03 Agent |
| Python 工程基础 | 虚拟环境、依赖管理、调用 HTTP API、读写文件 | 02 / 04 / 05 |
| Docker 入门 | 镜像、容器、挂载、Compose 文件怎么读 | 05 部署 |
| Git 基础 | 提交、分支、合并、解决冲突 | 05 / 06 |
