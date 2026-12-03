---
title: 延伸资源 · 数据
---

<p class="lead">本段内容的主要依据。每份只标出"它回答了哪个问题"，按需读。</p>

## 检索与知识库

- **Anthropic · Introducing Contextual Retrieval**（2024-09）— 知识卡 04 的数据来源：分块丢上下文的失败案例、49% / 67% 的实验结果、top-20 优于 top-5 的发现。
  https://www.anthropic.com/news/contextual-retrieval
- **Dify · 知识库 / Knowledge Pipeline** — 知识卡 04 和 Lab B 的操作依据：分段模式（通用 / 父子 / Q&A）、索引方式、混合检索与重排、元数据过滤、召回测试。
  https://dify.ai/zh/rag
- **Dify 文档 · 管理知识库内容** — 分块的管理操作：启用 / 禁用、编辑、把子块改写成检索钩子。
  https://dify-6c0370d8.mintlify.app/en/use-dify/knowledge/manage-knowledge/maintain-knowledge-documents

## 身份打通与标签

- **腾讯云开发者社区 · CDP 数据链路设计实践：OneID、标签计算与事件回流**（2026-06）— 知识卡 02、03 的依据：区分确定关系与弱关系、身份映射表结构、标签要有口径和更新机制。
  https://developer.cloud.tencent.com/article/2680952
- **有赞新零售 · 线上线下数据如何打通？构建 360° 客户画像的实战指南**（2026-01）— 主数据 + 关联 ID 规则、冲突处理、同步策略按敏感度分层、僵尸标签。
  https://www.xinlingshou.com/contents/articles/75570.html
- **阿里云开发者社区 · 电商公私域数据打通与用户画像搭建实践**（2026-06）— 公私域（抖音 / 企微 / 客服）One ID 匹配，以及数据同步延迟、Token 过期、增量拉取的工程处理。
  https://developer.aliyun.com/article/1744377
- **火山引擎 · 客户数据平台（私有化）数据管理常见问题** — OneID 是否可随策略重生成、一对多时的映射策略，可作为 CDP 产品的参考实现。
  https://www.volcengine.com/docs/7139/191847

## 数据就绪度与项目失败模式

- **IEEE Computer Society · Why AI Agents Fail: Fix Your Data Foundation**（2026-08）— 知识卡 05 的核心依据："Agent 会放大数据层的捷径"、碎片身份导致错误行动、权限策略未传递到运行时。
  https://www.computer.org/publications/tech-news/insider-membership-news/data-foundation-gap
- **10decoders · From Pilot to Production: 7 Data-Readiness Gaps**（2026-06）— 七类数据缺口清单，知识卡 05 的六项检查由此归纳。
  https://10decoders.com/blog/pilot-to-production-7-data-readiness-gaps-enterprise-ai-agents
- **Dynamisch · The Integration Wall: Why AI Pilots Fail**（2026-09）— "生产数据不是演示数据"的检查清单、机器调用者的鉴权、限流、Schema 漂移。
  https://dynamisch.co/insights/blogs/integration-wall-ai-pilots-fail-production
- **Scaler · Why Enterprise AI Pilots Fail, and How FDEs Get Them to Production**（2026-10）— 上线前 10 项检查，与需求阶段的验收标准和上线部署直接相关。
  https://www.scaler.com/topics/why-enterprise-ai-pilots-fails-and-how-fde-get-them-to-prodcution/

## 接入、质量与合规

- **企业微信开放平台 · 会话内容存档**（官方文档）— 知识卡 06"平台存档接口"的依据：开通条件、计费方式、私钥管理、接口说明。以官方文档当前版本为准。
  https://developer.work.weixin.qq.com/document/path/91360
- **Dify 文档 · 从外部数据源同步知识库**— 知识卡 06"协作工具同步"：Notion / Confluence / SharePoint / GitHub / 网页同步与定时任务。
  https://docs.dify.ai/en/guides/knowledge-base/create-from-notion-and-web
- **《中华人民共和国个人信息保护法》全文**（全国人大网）— 知识卡 07 引用的第 6、13、14、24、51、55、73 条原文。引用条款时以此文本为准。
  http://www.npc.gov.cn/npc/c30834/202108/a8c4e3672c74491a80b53a172bb753fe.shtml
- **GB/T 35273《信息安全技术 个人信息安全规范》**（国家标准全文公开系统）— 最小必要、个人信息影响评估（PIA）的模板来源，比法条更可操作。
  https://openstd.samr.gov.cn/bzgk/gb/

## 怎么读

读完每份回答一个问题：**它对我项目里的数据清单或就绪度清单有什么补充？** 有补充就加一行，没有就不加。
