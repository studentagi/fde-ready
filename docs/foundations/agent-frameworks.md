---
title: 基础轨 · Agent 框架与部署方式
---

<p class="lead">03 段用 Dify 搭 Agent，又用一百行 Python 手写了循环，没碰 LangChain、LangGraph、Agents SDK。这页补两张表：一张<strong>概念翻译表</strong>（03 段的每个概念在这几个框架里叫什么），一张<strong>框架 × 部署方式矩阵</strong>（不用 Dify 的话，Agent 怎么上线）。框架和 harness 的关系见下一页「Harness 是什么」。</p>

## 先把名字理清

| 名字 | 是什么 | 现在的地位 |
|---|---|---|
| LangChain | 最早的 LLM 应用库：模型封装、提示词模板、文档加载、链式调用 | 它的 Agent 抽象（AgentExecutor）已是旧代码；现在说“用 LangChain 做 Agent”，实际用的是 LangGraph |
| LangGraph | LangChain 团队做的 Agent 编排框架：把 Agent 写成一张状态图，节点是步骤，边是流转条件，自带持久化和人工中断 | 代码框架里最主流的一个，招聘要求里出现最多 |
| OpenAI Agents SDK | OpenAI 的轻量框架：Agent、工具、handoffs（Agent 之间转交）、guardrails、sessions | 概念少、上手快，和 OpenAI 模型配合最顺，也支持其他模型 |
| Claude Agent SDK | Anthropic 的 SDK：把 Claude Code 那套循环（工具、子 Agent、hooks、skills）开放给自己写脚本 | 适合文件、代码、终端类任务；企业知识库类场景用它较少 |
| LlamaIndex | 以数据接入和检索见长，RAG 为主，也有 Agent 功能 | 做知识库问答时常见，纯 Agent 编排用得少 |
| CrewAI、AutoGen | 多 Agent “角色分工”框架：几个角色互相对话完成任务 | 演示效果好，生产里可控性弱，企业项目用得少 |
| Dify | 可视化编排平台：画布、节点、工具、知识库、日志 | 非开发同事能看懂、能评审；复杂状态控制不如代码框架 |

读完这页，你应该能在招聘要求里看到任何一个名字时，知道它对应 03 段的哪张卡。

## 翻译表：03 段的概念 ↔ LangGraph

LangGraph 是代码框架里概念最全的，拿它做对照最清楚。

| 03 段的概念 | Dify 里 | LangGraph 里 | OpenAI Agents SDK 里 |
|---|---|---|
| 一轮循环：想 → 做 → 看（卡 02） | Agent 节点内部的迭代 | 一个图：`think` 节点调模型，`act` 节点执行工具，条件边决定回 `think` 还是结束 | `Runner` 循环：模型 → 工具 → 模型，直到产出最终输出 |
| 上下文：消息列表（卡 03） | Agent 节点自动维护 | `State` 里的 `messages`，用 `add_messages` 追加 | 会话由 `Session` 对象维护 |
| 刹车：步数、预算（卡 02） | 最大迭代次数；预算要自己在代码节点里做 | 在节点里判断，走条件边到 `END` | `MaxTurnsExceeded` 异常，可以捕获 |
| 工具（卡 05） | 工具列表，OpenAPI 导入 | Python 函数 + schema，模型通过 `tools` 参数看到 | `@function_tool` 装饰的函数 |
| 记忆：跨运行（卡 06） | 需自建 `member_memory` 表 | `checkpointer`（按 `thread_id` 存状态）；用户记忆仍要自己存表 | `Session`（内存或 SQLite） |
| 多 Agent：编排者-工作者（卡 07） | 多个 Agent 节点 + 变量传递 | 子图：一个图作为另一个图的节点 | `handoffs`：Agent 把对话转交给另一个 Agent |
| 人在环路：审批（卡 08） | 人工审批节点（企业版）或中途暂停 | `interrupt()`：节点停住，等人用 `Command(resume=...)` 恢复 | 把“等审批”做成一个工具，或在循环外加一道 |
| 硬约束用代码（卡 08） | 代码节点 | 直接写在节点里 | `guardrails`：输入 / 输出检查器，不过就拦 |
| 运行轨迹（评测段卡 05） | 运行详情 | 每个 `thread_id` 的状态历史；可接 LangSmith | 每次运行返回完整 `RunResult`，含所有工具调用 |

看完这张表你会发现：没有哪个概念是 03 段没讲的，区别只是“谁来管循环”。Dify 替你管，LangGraph 让你自己画出来，Agents SDK 用一个循环帮你管。

## 不用 Dify，Agent 怎么上线

部署方式和框架是两个维度。框架决定代码长什么样，部署方式决定它跑在哪、谁来管持久化和队列。

| | 平台自托管 | 代码框架自己跑 | 框架官方运行时 |
|---|---|---|---|
| 怎么做 | Dify / Coze / n8n 用 Docker Compose 起在公司机器上，Agent 在平台里跑 | LangGraph、Agents SDK 写的 Agent 本质是 Python 代码：FastAPI + Uvicorn 打成容器；状态存 Postgres（LangGraph 的 checkpointer 直接支持）；长任务走队列或持久化执行引擎（Celery、Temporal、Hatchet） | LangGraph 有 LangSmith Deployment（原 LangGraph Platform），提供持久化、流式、任务队列、定时触发；自托管版要自己配 Postgres 和 Redis，并需要许可 Key。deepagents 有配套的 Deep Agents Deploy |
| 你要运维的 | 平台本身：数据库、卷、升级 | 容器、Postgres、队列、监控 | 运行时 + 数据库 + 许可 |
| 持久化 / 审批中断 | 平台内置（企业版有人工审批节点） | LangGraph：checkpointer + `interrupt()`；Agents SDK：Session + 自己做审批 | 内置 |
| 适合 | 业务方要参与评审、流程以工作流为主 | 有开发团队、Agent 是产品核心、要和现有系统集成 | 已深度使用该生态、不想自己做运维 |

多数企业的代码框架项目走中间那条路。原因不是官方运行时不好，而是许可和数据驻留的问题：内网要求严格的公司更愿意自己管 Postgres。

案例用第一条路（Dify 自托管）。05 部署段的 Lab 会把工具服务打成镜像，再加一个选做：把 Lab 03 D 的 LangGraph Agent 也打成镜像，用同一个 Dockerfile 模式。

## 什么时候离开 Dify，写代码

不是项目大了就要写代码。看下面几条，中了两条以上再考虑：

| 信号 | 为什么 Dify 吃力 |
|---|---|
| 流程需要版本化评审、diff、回滚 | Dify 的 DSL 能导出，但评审一个画布比评审代码难 |
| 状态很复杂：几十个字段、多个 Agent 共享、需要部分重算 | 画布上的变量传递会变成一张蜘蛛网 |
| 要和现有系统集成得很深：复用公司的鉴权、重试、配置 | 代码框架里就是几行 import；Dify 里要绕 |
| 需要精细的流式输出、并发控制、长任务断点续跑 | Dify 的流式和暂停能力有限，长任务要自己拼 |
| 团队全是开发，没有业务方需要看画布 | Dify 最大的优势（可视化协作）用不上 |

反过来，业务方要参与评审、流程以确定性工作流为主、团队里没有专职开发，Dify 这类平台是更好的起点。很多企业的做法是两者并存：Dify 做业务侧的流程，代码框架做核心 Agent。

## 几个常见误解

**“学了 LangGraph 就会做 Agent 了。”** LangGraph 是表达方式，不是能力。循环怎么刹车、上下文怎么放、工具怎么设计，这些在 03 段，不在框架里。面试里问“Agent 跑飞了怎么办”，答案不会是“用 LangGraph”。

**“框架越新越好。”** 这几个框架的 API 一年里改过多次（OpenAI Agents SDK 的 Session、LangGraph 的 prebuilt 写法都变过）。学概念，查文档，别背 API。

**“Dify 是低代码，不专业。”** 企业的核心诉求之一是让业务方看得懂、改得动。Dify 把这一点做到了，代价是复杂场景要绕。专业的表现是选对工具，不是用最难的工具。

## 一个练习（15 分钟）

打开 Lab 03 的 `agent_langgraph.py`（约 70 行），对照上面的翻译表，找到：

1. `State` 里的 `messages` 是哪一行；`add_messages` 起什么作用
2. 两个刹车分别在 `think` 和 `act` 的哪一行
3. `review` 节点里的 `interrupt()` 对应 Dify 的哪个节点；恢复运行要传什么
4. 如果要加第二个 Agent（比如“评估者”），应该在图里加节点，还是做成子图？为什么

能答出来，招聘要求里的 LangGraph 就不再是陌生的词。想亲手跑一遍，做 Lab 03 的 D 部分。

<Faq items='[
  {"q":"面试里被问 LangGraph，我最少要能说什么？","a":"三点：它把 Agent 建模成状态图，节点是步骤、条件边决定流转；checkpointer 让状态跨步骤持久化，也是人工中断能停下来的前提；它适合需要精细控制流程、和现有代码集成的场景，简单流程用 Dify 这类平台更快。然后举 Lab 03 D 的例子。"},
  {"q":"企业里用 Dify 多还是用 LangGraph 多？","a":"都有。业务侧、非开发团队参与多的项目用 Dify 这类平台多；有开发团队、Agent 是产品核心的项目用代码框架多。FDE 两种都要能读，能在一个之间翻译。"}
]' />
