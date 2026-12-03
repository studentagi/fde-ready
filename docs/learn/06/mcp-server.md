---
title: 知识卡 03 · 把工具封装成 MCP server
---

<p class="lead">Lab 03 的工具服务是一个 HTTP 接口，只有这个项目的 Dify 在用。把它包成 MCP server 之后，<strong>公司里任何支持 MCP 的 Agent 都能直接调用</strong>，下一个项目接同一套数据时不用再写一遍。</p>

## 从 HTTP 接口到 MCP server

基础轨[「MCP 是什么」](/foundations/mcp)讲过：MCP 是 Agent 和外部系统之间的标准插头，把“每个 Agent 对每个系统写一遍接入”变成“每个系统暴露一次，所有 Agent 都能用”。

Lab 03 的 `tools_server.py` 已经有六个函数，每个函数有参数、有返回、有说明。包成 MCP server 只是把它们注册到一个 MCP 服务里，几十行：

```python
from mcp.server.mcpserver import MCPServer   # mcp 2.x；1.x 里叫 FastMCP
mcp = MCPServer("lab-mcp", instructions="私域复购运营的只读工具，全部只读。")

@mcp.tool()
def users_profile(member_id: str) -> dict:
    """查询会员等级、城市、偏好、距上次购买天数、上次触达结果。"""
    return call(ts.users_profile, member_id=member_id)
```

函数签名就是参数 schema，docstring 就是给模型看的工具说明。这就是为什么 03 段卡 05 要求工具说明认真写：写好了，换一种暴露方式不用改。

完整代码在 `public/data/lab06/mcp_server.py`，离线自检一条命令：`python mcp_server.py --selftest`。

## 三条红线

封装成 MCP server 之后，能调它的 Agent 多了，红线要比之前更清楚：

| 红线 | 含义 | 怎么落实 |
|---|---|---|
| 只读 | 不提供任何写接口；写操作由审批后的执行系统做 | 五个工具全部是查询；server 的 `instructions` 里写明“全部只读” |
| 按权限 | 调用方只能拿它有权限看的数据 | server 层校验调用方身份；按会员范围过滤 |
| 审计 | 每次调用有记录 | 工具层写日志（谁、何时、查了谁），和 05 段的请求级日志合并 |

## 粒度：按系统，不按接口

一个系统一个 server，不要一个接口一个 server。案例里：

| MCP server | 暴露什么 | 谁会用 |
|---|---|---|
| `lab-mcp`（会员数据） | 画像、订单、工单、会话、活动、今日名单 | 复购诊断 Agent、触达工作流、评测脚本 |
| `wecom-mcp`（企微连接器） | 查好友关系、查会话摘要、提交待审消息（写操作，需审批） | 复购 Agent、客服 Agent、新客激活 Agent |

企微连接器是第二个项目最常被拿走的资产。它的写操作（发消息）不放进诊断 Agent 的工具列表，只给审批后的执行流程用，这是 03 段“L3 动作不做成 Agent 工具”的原则在 MCP 层的延续。

## Dify 里怎么用

- Dify 1.6 起内置 MCP：工具 → MCP → 添加服务器，填地址。更早的版本用「MCP SSE」插件，只支持 SSE 传输。
- Dify 跑在 Docker 里时，地址用 `host.docker.internal:8001`，不是 `127.0.0.1`。
- 诊断 Agent 的工具列表里，把原来 OpenAPI 导入的工具换成 MCP server 提供的，名字和参数一样，系统提示不用改。
- 换完跑一次评测（04 段门禁），确认通过率没变。接入方式变了，行为不应该变。

## 这张卡的产出

一个 MCP server；一张“系统 → server → 谁会用”的表；换接入方式后的评测报告。

<Check id="s06:02" label="MCP server 跑起来并被 Dify 调用；三条红线在代码里能指出；换接入后评测通过率不变" />

<Faq items='[
  {"q":"包成 MCP server 之后，原来 Lab 03 的 HTTP 接口还要保留吗？","a":"可以保留，评测脚本和调度服务还在用它。两种暴露方式共用同一组函数，不增加维护量。等所有调用方都迁到 MCP，再停 HTTP 接口。"},
  {"q":"公司的系统没有 API，只有数据库，怎么做连接器？","a":"工具层直接查数据库，用只读账号，把查询结果整理成模型看得懂的字段。连接器封装的是“怎么从这个系统拿数据”，不要求系统有 API。"}
]' />
