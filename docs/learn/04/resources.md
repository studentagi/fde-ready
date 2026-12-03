---
title: 延伸资源 · 评测
---

<p class="lead">评测这个领域，一手资料比二手总结可靠得多。下面几篇是知识卡的直接依据，读的时候对照案例里的 15 条用例，想“这一段放到我的项目里怎么用”。</p>

## 必读

- **Anthropic · Demystifying evals for AI agents**（2026-01）— trial / grader / transcript 的框架，三类判分器，pass@k 与 pass^k，用 transcript 采样找失败，“评测先于开发”。知识卡 01、02、03、06 的主要依据。
  https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- **OpenAI · Evaluation best practices** — 评测集从哪来（人工、真实流量、合成）、持续评测、grader 的几种形态和校准。知识卡 02、07 的补充。
  https://platform.openai.com/docs/guides/evaluation-best-practices
- **Sierra · τ-bench** — pass^k 这个指标的出处；零售和航空两个领域的客服 Agent 基准，用来理解“单次通过率”和“连续可靠”之间的差距。知识卡 03 引用的 61% → 25% 来自这里。
  https://arxiv.org/abs/2406.12045
- **Dify · 批量运行** — 上传 CSV 对同一个应用批量运行；早期以文本生成应用为例，Workflow 同样支持。Lab 04 A 的工具依据；API 部分见 Dify 文档「工作流 API」的 `/workflows/run`。
  https://my.oschina.net/Dify/blog/10092610

## 选读

- **Claude · The anatomy of effective commerce agents**（2026-09）— 电商 Agent 的评测实践：和业务专家一起写用例、每条用户流程 50–100 条用例起步、线上 transcript 是新用例的最大来源。和案例的私域运营场景最接近。知识卡 01、08 的补充。
  https://claude.com/resources/articles/the-anatomy-of-effective-commerce-agents
- **OpenAI · A practical guide to building agents** — 第 5 节“评估 Agent 的表现”，和本段的区别与互补。
  https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf

## 工具（用到再看）

- **promptfoo** — 开源的评测工具，用 YAML 写评测集和断言，支持多家模型。评测集超过 50 条、需要网页看结果时可以考虑。
  https://www.promptfoo.dev/docs/intro/
- **Ragas** — 面向 RAG 的评测库，知识库问答类项目可以直接用它的指标。
  https://docs.ragas.io/

<Faq items='[
  {"q":"这些文章有中文版吗？","a":"Anthropic 和 OpenAI 的部分文章有社区翻译，但术语翻译不统一。建议读英文原文，遇到 trial、grader、pass^k 这类词对照本段的中文译法。"},
  {"q":"企业内部要给业务方讲评测，用哪篇？","a":"用知识卡 04 的七行报告，加上知识卡 08 的四周观察表。业务方关心的是“能不能上线、上线后怎么盯”，不是评测方法本身。"}
]' />
