---
title: 延伸资源 · Agent
---

<p class="lead">这一段的内容主要来自 Anthropic 工程团队 2025 年下半年到 2026 年的几篇实践总结，它们是目前关于“怎么把 Agent 做到生产环境”最系统的一手资料。按顺序读，每篇 20–30 分钟。</p>

## 必读

- **Anthropic · Building Effective Agents** — 工作流与 Agent 的区分、五种模式。知识卡 01 的基础。
  https://www.anthropic.com/research/building-effective-agents
- **Anthropic · Effective context engineering for AI agents** — 把上下文当有限资源；按需检索、结构化笔记、子 Agent 隔离。知识卡 03、04 的依据。
  https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- **Anthropic · Writing effective tools for agents** — 工具选择、命名空间、高信号返回、token 效率、评估驱动。知识卡 05 的依据。
  https://www.anthropic.com/engineering/writing-tools-for-agents
- **Anthropic · Code execution with MCP** — 让模型写代码去调工具、在执行环境里处理结果，token 最高减少 98.7%。知识卡 04 “按需加载”的出处。
  https://www.anthropic.com/engineering/code-execution-with-mcp
- **Anthropic · Effective harnesses for long-running agents** — 初始化 Agent + 执行 Agent、功能清单作为护栏、每次推进一项、留产物给下一次。知识卡 07 “长任务”部分的出处。
  https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- **OpenAI · A Practical Guide to Building Agents** — 护栏的三类手段、人工介入的三种形态。知识卡 08 的依据。
  https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf
- **OpenAI · A practical guide to building agents（模型选择一节）** 与各厂商的 Function Calling 文档 — 知识卡 09 的方法依据；具体型号和价格以评测当天的官方页面为准，本站不列。

## 选读

- **LangGraph 官方文档 · Graph API** — 状态图、条件边、checkpointer、interrupt。Lab 03 D 的依据；概念对照见基础轨[Agent 框架怎么选](/foundations/agent-frameworks)。
  https://docs.langchain.com/oss/python/langgraph/graph-api
- **Claude · Building agents that reach production systems with MCP**（2026-04）— 工具搜索（工具定义 token 减少 85% 以上）、用代码处理工具结果（约减少 37%）、MCP 与 Skills 的配合。
  https://claude.com/blog/building-agents-that-reach-production-systems-with-mcp
- **Anthropic · Equipping agents for the real world with Agent Skills** — 把“怎么做一件事”的流程知识放进文件，按需加载。复用与移交段会用到。
  https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- **AWS · Four layers of context engineering for production AI agents**（2026-11）— 一个开源多 Agent 数据分析系统怎么落地上下文管理的四层，有代码。
  https://aws.amazon.com/blogs/machine-learning/four-layers-of-context-engineering-for-production-ai-agents-how-deep-insight-applies-them-in-working-code/
- **OWASP · Top 10 for LLM Applications 2025** — 第 6 条“过度代理”，知识卡 08 引用的概念出处。
  https://genai.owasp.org/llm-top-10/
- **Dify · v1.6.0 内置双向 MCP 支持** — 在 Dify 里把 MCP server 当工具、把工作流发布成 MCP server。
  https://dify.ai/blog/v1-6-0-built-in-two-way-mcp-support
- **Dify 文档 · Agent 节点** — ReAct / Function Calling 策略、最大迭代数、MEMORY 配置。
  https://docs.dify.ai/zh/guides/workflow/node/agent

## 怎么读

每读一篇，回到你的 Lab 03 轨迹里找一处对应：这一步 Agent 做对了什么、做错了什么、文章里的哪个做法能改它。
