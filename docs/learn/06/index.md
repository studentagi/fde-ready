---
title: 06 复用与移交
---

<p class="lead">资产留下来，能力交出去。FDE 交付完会离开，这一段决定离开时留下的是<strong>一套下一个项目直接能用的资产，和一个不需要你也能改动它的内部团队</strong>，还是一串“有事找原来的工程师”的群消息。</p>

<div class="meta-row">
  <span>⏱ 建议课时 <b>4–5 小时</b></span>
  <span>🧩 知识卡 <b>7 张</b></span>
  <span>🧪 Lab <b>1 个（三部分）</b></span>
  <span>📦 产出 <b>MCP server + Skill 与规则库 + 评测集模板 + runbook 与架构文档 + 交接计划</b></span>
</div>

## 这段在干什么

| 项目 | 内容 |
|---|---|
| FDE 的角色 | 从“做系统的人”变成“让接手的人会做的人”：第一天定退出标准，全程并肩做，最后三周逐步撤出 |
| 输入 | 00–05 段的全部产出：工具服务、两个 Dify 应用、评测集与判分器、部署配置、第一周记录、失败归因 |
| 产出物 | 退出标准表、四类可复用资产、runbook、架构文档、交接计划、两次演练记录 |
| 常见误解 | “交接是最后一周的事”。退出标准第一天就定，复用的东西全程在抽，交接只是在最后检验它们 |

Gartner 对后一种结局的预测不客气：到 2028 年，70% 由供应商 FDE 建的 Agent 会因为成本失控和内部团队无法自己演进而被放弃<RichMediaReference>["https://www.gartner.com/en/newsroom/press-releases/2026-09-29-gartner-predicts-70-percent-of-enterprises-will-abandon-agentic-ai-built-by-vendor-forward-deployed-engineering-by-2028"]</RichMediaReference>。它给的药方里有一条和这一段完全对应：知识转移和退出策略要从签约第一天就写进去。

```mermaid
flowchart LR
    D["第一天<br/>定退出标准<br/>指定内部维护人"] --> B["全程<br/>维护人并肩做<br/>代码进公司仓库"]
    B --> R["撤离前三周<br/>维护人做，FDE 看<br/>runbook 按卡点补"] --> X["撤离后<br/>FDE 投入逐次递减 = 成功<br/>还在被叫回来 = 失败"]
    B -.-> A["随时<br/>遇到第二次重复就抽成资产<br/>连接器 / Skill / 规则库 / 评测模板"]
```

| # | 卡 | 一句话 |
|---|---|---|
| 01 | [第一天就定退出标准](/learn/06/exit-criteria) | 退出标准是三条：维护人独立处理异常、独立改规则、有响应约定；从第一天倒推 |
| 02 | [什么值得复用，什么时候抽](/learn/06/reuse) | 四类资产：连接器、Skill、提示词与规则库、评测集模板；出现第二次重复时再抽 |
| 03 | [把工具封装成 MCP server](/learn/06/mcp-server) | 一个系统一个 server；只读、按权限、审计三条红线；Dify 里换接入后评测不变 |
| 04 | [Skill：把流程知识写成文件](/learn/06/skills) | 三个 Skill 加一个规则库；系统提示缩到五行；MCP、Skill、规则库、系统提示的分工 |
| 05 | [评测集模板化](/learn/06/eval-template) | 列结构和通用判分器固定，新场景只填内容和场景规则 |
| 06 | [交接材料：runbook 与架构文档](/learn/06/handover-docs) | runbook 写到没做过的人能照着走；架构文档一页五个问题 |
| 07 | [知识转移怎么做才算数](/learn/06/knowledge-transfer) | 三类人三种标准；三周撤出节奏；让对方做，卡住再讲 |

## Lab 与其余模块

[Lab 06](/learn/06/lab) 三部分：A 把 Lab 03 的六个工具包成 MCP server 并接进 Dify，换接入后评测通过率不变；B 把复购 Agent 拆成三个 Skill 和一个规则库，把系统提示缩到五行，改一条规则看两个应用是否都跟着变；C 用 runbook 让一个没参与的人（或一个空白 AI 会话）处理“投诉用户被触达”的异常，把卡点写回文档。选做：用评测集模板填一个新客激活场景并跑出报告。然后是 [常见坑](/learn/06/pitfalls)、[学完能做到](/learn/06/checklist)、[延伸资源](/learn/06/resources)。

## 现在能做的准备

- 把 00–05 段的产出物列一遍，分两栏：“这个项目特有”和“下次还能用”
- 翻到 01 段需求卡里的「推广计划」，找到维护人那一行。到这一段结束时，那个人（或你扮演的那个人）要能独立处理一次异常
- 确认 `pip install mcp` 能装上，看一眼装的是 1.x 还是 2.x
