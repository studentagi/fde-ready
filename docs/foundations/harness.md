---
title: 基础轨 · Harness 是什么：开源 harness 与业界做法
---

<p class="lead">Agent = 模型 + harness。模型负责推理，harness 负责其他一切：循环、执行工具、管上下文、记忆、刹车、持久化、审批、记录。03 段你其实已经用过三种 harness：<strong>Dify 的 Agent 节点、Lab C 手写的循环、Lab D 的 LangGraph 零件</strong>。这页讲业界怎么分工、开源有哪些、什么时候该换。</p>

## Harness 里装什么

| 子系统 | 做什么 | 03 段对应 |
|---|---|---|
| 循环 | 调模型、解析它要调什么工具、执行、把结果放回去、再调 | 卡 02 |
| 上下文管理 | 决定每次调模型时它看到什么；太长了压缩或卸载 | 卡 03、04 |
| 工具层 | 工具注册、参数校验、执行、超时、错误回传 | 卡 05 |
| 记忆与持久化 | 跨运行保存状态，断了能接着跑 | 卡 06、Lab D 的 checkpointer |
| 刹车与护栏 | 步数、预算、重复调用、动作白名单 | 卡 02、08 |
| 人工介入 | 停下来等人，恢复后继续 | 卡 08、Lab D 的 interrupt |
| 可观测 | 每一步的记录，供评测和排障 | 评测段卡 05 |

一个最小 harness 几十行就够（Lab C）。生产级 harness 几万行，差别在上面七项各做了多细。

## 开源 harness 一览

| Harness | 来源 / 许可 | 特点 | 适合 |
|---|---|---|---|
| Dify Agent 节点 | Dify，开源 | 平台内置，可视化，审批和日志跟平台走 | 业务流程、非开发团队参与 |
| deepagents | LangChain，MIT | 自带规划工具、子 Agent、文件系统、Skills、上下文自动压缩；模型无关；2026 年起有配套部署方案 | 研究、分析、需要规划和子 Agent 的中长任务 |
| Claude Agent SDK | Anthropic | 把 Claude Code 的 harness 开放出来：工具循环、子 Agent、上下文管理、MCP、hooks | 代码、文件、终端类任务；和 Claude 模型配合 |
| Strands Harness SDK | AWS，开源 | 模型驱动循环；上下文自动卸载与压缩（用量到 85% 时主动压缩） | AWS 生态、Bedrock 模型 |
| OpenAI Agents SDK | OpenAI，开源 | 轻量：循环、工具、handoffs、guardrails、sessions | 想少写代码、快速起步的团队 |
| LangGraph | LangChain，MIT | 不是完整 harness，是搭 harness 的零件：状态图、checkpointer、interrupt | 要自己控制每个细节的核心 Agent |
| OpenHands、smolagents 等 | 社区 | 面向特定领域（编程、数据分析）的完整 harness | 参考其设计，不一定直接用 |

来源：Strands 对“模型 + harness”的说明<RichMediaReference>["https://strandsagents.com/docs/learning/how-agents-really-work/"]</RichMediaReference>；LangChain 关于 deepagents 与 harness engineering 的文章<RichMediaReference>["https://www.langchain.com/blog/deep-agents-deploy-an-open-alternative-to-claude-managed-agents"]</RichMediaReference>。

## 业界怎么做

2026 年初，“harness engineering”被正式叫成一个学科<RichMediaReference>["https://www.langchain.com/blog/deep-agents-deploy-an-open-alternative-to-claude-managed-agents"]</RichMediaReference>；国内信通院 9 月的报告译作“驾驭工程”，把它定义为“为智能体构建完整运行环境、约束规则与反馈闭环的系统工程方法”<RichMediaReference>["http://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/P020261116420130077369.pdf"]</RichMediaReference>。

有一项证据值得记住：2026 年一项对 11 个生产级编程 Agent（Claude Code、Codex CLI、Gemini CLI、OpenHands、Aider 等）的源码研究发现，没有一个使用通用 Agent 框架，全部是手写的异步循环加确定性检索；扩展性上 SKILL.md 格式的采用（9/11）略多于 MCP（8/11）<RichMediaReference>["https://arxiv.org/html/2609.00006v1"]</RichMediaReference>。这不是说框架没用，而是说：最懂 Agent 的团队把 harness 的核心握在自己手里，框架只是省力的工具。

企业里的分工大致是三类：

| 场景 | 常见做法 | 原因 |
|---|---|---|
| 业务流程（客服话术、报告生成、审批流） | 平台 harness：Dify、Coze、n8n | 业务方要看得懂、改得动；流程以确定性为主 |
| 开发工具（代码审查、测试、数据处理脚本） | SDK harness：Claude Agent SDK、deepagents | 团队是开发，任务需要规划和子 Agent |
| 核心产品 Agent | LangGraph 零件自搭，或直接手写 | 每个细节要可控，要和现有系统集成 |

## 案例的 Agent 该用哪种

诊断 Agent：五个只读工具、最多 12 步、一道审批。这是最简单的形态，Dify 的 Agent 节点够用。什么时候该考虑换：

- 任务变成几十步、需要先规划再执行 → deepagents 这类带规划的 harness
- 多个 Agent 要协作、互相转交 → LangGraph 子图或 Agents SDK 的 handoffs
- 要在公司代码库里版本化、评审、和现有服务同仓部署 → 离开平台，用代码 harness（见上一页的部署矩阵）

换 harness 不换的，是 03 段八张卡的内容：工具设计、上下文、刹车、护栏，在哪一种 harness 里都要你自己定。

## 一个练习（10 分钟）

打开 Lab 03 的 `agent_langgraph.py`，对照上面的“Harness 里装什么”表，把七个子系统各标出对应行；再打开 Dify 的 Agent 节点设置，看七项里哪些是 Dify 替你做了、哪些你要自己配。

<Faq items='[
  {"q":"harness 和 framework 有什么区别？","a":"framework 是你用来搭东西的库；harness 是搭好后围着模型跑的那套系统。LangGraph 是框架，用它搭出来的 agent_langgraph.py 是一个 harness。deepagents、Claude Agent SDK 既是框架也直接提供现成的 harness。"},
  {"q":"面试里被问 harness，最少要能说什么？","a":"Agent 等于模型加 harness；harness 管循环、工具、上下文、记忆、刹车、审批、记录；能举一个自己写过的例子（Lab C），再说清什么时候用现成的、什么时候自己写。"}
]' />
