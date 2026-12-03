---
title: 延伸资源 · 复用与移交
---

<p class="lead">这一段的资料分两类：格式标准（MCP、Skill）看官方规范，交接方法看运维和 SRE 的成熟实践。每项标注对应的知识卡。</p>

## 必读

- **Gartner · 2026-09-29 新闻稿** — “到 2028 年 70% 的企业会放弃由供应商 FDE 建的 Agent”，原因是成本失控和内部无法自己演进；文中给出签约前、实施中、撤离时三阶段的建议。整个 06 段的出发点。
  https://www.gartner.com/en/newsroom/press-releases/2026-09-29-gartner-predicts-70-percent-of-enterprises-will-abandon-agentic-ai-built-by-vendor-forward-deployed-engineering-by-2028
- **Agent Skills 开放标准** — `SKILL.md` 的格式：元数据、目录结构、渐进式加载。知识卡 04 和 Lab 06 B 的依据。
  https://agentskills.io
- **MCP 规范 · Python SDK** — 官方 Python SDK，`MCPServer`（2.x，旧名 `FastMCP`）的装饰器写法和三种传输方式。知识卡 03 和 Lab 06 A 的依据。
  https://github.com/modelcontextprotocol/python-sdk
- **Anthropic · Equipping agents for the real world with Agent Skills** — Skill 的设计动机：流程知识和组织上下文用文件夹组织，按需加载。知识卡 04 的来源。
  https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- **Google SRE Book · Practical Alerting** — 告警和 playbooks 的关系：“每个告警都应对应一个 playbook”。知识卡 06 runbook 的来源。
  https://sre.google/sre-book/practical-alerting/

## 选读

- **11 个编程 Agent 的 harness 源码研究** — 生产级 Agent 如何组织工具、Skill、上下文；哪些用通用框架、哪些自己写。基础轨 harness 页和知识卡 04 的数据来源。
  https://arxiv.org/html/2609.00006v1
- **MCP 规范 · 权限与安全考量** — MCP server 暴露给更多调用方之后要注意什么：Token 透传、混淆代理人、SSRF。知识卡 03 三条红线的背景。
  https://modelcontextprotocol.io/specification/

## 模板（用到再看）

- **Awesome Agent Skills** — 社区 Skill 示例仓库，看别人怎么写 description 和步骤。
- **Dify 文档** — 搜 "MCP" 和 "Skills"，看你所用版本支持到哪一步；Lab 06 A、B 的版本差异以此为准。

<Faq items='[
  {"q":"企业里已经有自己的运维文档体系，还要按这里的 runbook 结构写吗？","a":"结构可以跟企业的，内容不能少：每日检查、异常处理到“手能照着做”的程度、找谁。企业的模板缺哪一段就补哪一段。"},
  {"q":"Skill 标准还在变，现在学的东西会不会很快过时？","a":"格式细节可能变，但“流程写成文件、按需加载、规则和步骤分开”这三个做法不会变。抓住这三点，格式变了改开头两行就行。"}
]' />
