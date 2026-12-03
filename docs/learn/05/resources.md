---
title: 延伸资源 · 部署
---

<p class="lead">部署这一段的内容偏工程，官方文档比文章可靠。下面按“先读什么”排序，每项标注对应的知识卡。</p>

## 必读

- **Dify · Docker Compose 部署文档** — 安装、升级、环境变量、卷的说明。知识卡 03 的依据；对照你本机的 compose 文件读。
  https://docs.dify.ai/zh/getting-started/install-self-hosted/docker-compose
- **Dify · 工作流 API** — `/workflows/run` 的阻塞与流式模式、返回结构、错误码。知识卡 02 和 Lab 05 B 的依据。
  https://docs.dify.ai/zh/guides/application-publishing/developing-with-apis
- **Docker · Compose 文件参考** — 服务、卷、健康检查、depends_on 的写法。Lab 05 A。
  https://docs.docker.com/compose/
- **vLLM 文档** — 生产级推理框架：显存分页、连续批处理、OpenAI 兼容接口、工具调用。知识卡 08 的依据。
  https://docs.vllm.ai/
- **Ollama 文档** — 单机跑开源模型的最快方式，Dify 内置支持。知识卡 08 的验证阶段用。
  https://github.com/ollama/ollama/blob/main/README.md
- **OWASP · Top 10 for LLM Applications 2025** — 知识卡 05 对应的四条：提示注入、敏感信息泄露、过度代理、不受控消耗。
  https://genai.owasp.org/llm-top-10/

## 选读

- **Anthropic · Effective harnesses for long-running agents** — 长任务的初始化 Agent / 执行 Agent、功能清单作护栏。和本段的“调度服务 + Agent”分工是同一思路。
  https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- **12-Factor Apps** — 2011 年的方法论，“配置走环境变量”“日志是事件流”“易 Disposable”这几条在 Agent 服务上完全适用。知识卡 03、04 的来源。
  https://12factor.net/zh_cn/
- **LangSmith Deployment 文档** — 如果走 LangGraph 官方运行时，看它要哪些依赖（Postgres、Redis、许可 Key）。对照基础轨的部署矩阵。
  https://docs.langchain.com/langsmith/deployments

## 工具（用到再看）

- **Temporal、Hatchet** — 持久化执行引擎：长任务断点续跑、重试、定时。调度服务的需求超出一个脚本能承载时考虑。
- **Langfuse、LangSmith** — 开源 / 商业的 LLM 可观测平台。多个 Agent 要统一看日志和评测时考虑，日志字段按知识卡 04 设计可以直接迁移。

<Faq items='[
  {"q":"Docker 不熟，要先学多久？","a":"会用 Compose 起服务、看日志、进容器、改卷，这四件事够做 Lab 05 A，半天。基础轨的 Docker 入门在编写中，先看 Docker 官方的前三篇教程。"},
  {"q":"企业用的是 Kubernetes，Lab 学的 Compose 还有用吗？","a":"镜像的做法完全一样，只是编排工具不同。Dockerfile 写对了，迁到 Kubernetes 只是换一份编排文件，由运维主导。"}
]' />
