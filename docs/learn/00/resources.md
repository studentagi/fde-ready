---
title: 延伸资源 · 进场
---

<p class="lead">关于 FDE 这个角色和"企业 AI 为什么落不了地"，下面几份是本段内容的依据。优先看前两份，它们是 2026 年下半年少见的一手实践总结。</p>

## FDE 是什么、怎么工作

- **Atlassian · Forward Deployed Engineering Playbook**（2026-10）— 100 多家企业客户、80 多个生产 Agent 的四条经验：选对问题、治理是架构的一部分、嵌进已有的工作流、优化系统而不是模型。知识卡 01 第四关和 Lab 00 的打分维度都参考了它。
  https://www.atlassian.com/blog/guides-research/forward-deployed-engineering-playbook
- **Aptly Technology · Forward-Deployed AI Engineering Industry Report 2026**（2026-10）— 总览里的三组失败率（MIT NANDA 95% / RAND 80% / Gartner 59%）和 Gartner 的三大结构性失败模式都出自这里：范围错配、接入失控、无人接手的移交。还有一条对第六段很重要的预测：2028 年 70% 的 FDE 主导项目会因依赖供应商而被放弃。
  https://www.aptlytech.com/wp-content/uploads/2026/10/AptlyTech_Forward-Deployed-AI-Engineering-Industry-Report_2026-v2-1.pdf
- **Arion Research · The Forward Deployed Engineer**（2026-09）— Palantir 2005 年创立、2011 年正式定名 Delta / Echo 双人模式的历史；FDE 岗位 643 → 5,330 的数据来源。
  https://www.arionresearch.com/blog/the-forward-deployed-engineer-why-enterprise-ais-biggest-bottleneck-created-its-hottest-role
- **FDE Academy · How Forward Deployed Engineers Build AI Platforms**（2026-07）— 把 FDE 的工作拆成四层：数据接入、检索与上下文、编排、评测。可以对照本站的六段看哪些是重叠的。
  https://fde.academy/blog/how-forward-deployed-engineers-build-enterprise-ai-platforms

## 企业 AI 为什么落不了地

- **Anthropic · Building Effective Agents** — "先找最简单的方案"：很多场景不需要 Agent，一个工作流甚至一个脚本就够。场景矩阵里"痛度低、数据差"的格子，多半就该用脚本解决。
  https://www.anthropic.com/research/building-effective-agents
- **AWS · AI agents in enterprises: Best practices with Amazon Bedrock AgentCore**（2026-02）— 从一个 Agent 到几十个团队的组织扩展路径（crawl / walk / run），以及平台团队该管什么。第六段"复用"的组织部分参考了它。
  https://aws.amazon.com/blogs/machine-learning/ai-agents-in-enterprises-best-practices-with-amazon-bedrock-agentcore/
- **Dynamisch · The Integration Wall: Why AI Pilots Fail**（2026-09）— "集成墙"：Demo 和生产之间隔着鉴权、限流、Schema 漂移、运维交接。
  https://dynamisch.co/insights/blogs/integration-wall-ai-pilots-fail-production

## 怎么读

读完每份回答一个问题：**它对我手上的项目意味着第几关没过？**
