"""
Lab 06 A · 把 Lab 03 的工具服务包成 MCP server。
复用 tools_server 里的六个只读函数，用官方 mcp SDK 暴露成 MCP 工具（mcp 1.x 的 FastMCP 与 2.x 的 MCPServer 用法相同，脚本两者都兼容）。

    pip install mcp
    python mcp_server.py                 # 默认 SSE，监听 127.0.0.1:8001，地址 http://127.0.0.1:8001/sse
    python mcp_server.py streamable      # Streamable HTTP，地址 http://127.0.0.1:8001/mcp
    python mcp_server.py --selftest      # 不起服务，离线列工具并调一次

Dify 里：工具 → MCP → 添加服务器，填上面的地址（Dify 在 Docker 里时用 host.docker.internal）。
Dify 1.6 之前没有内置 MCP，用「MCP SSE」插件，只支持 SSE。
"""
import asyncio
import sys
from pathlib import Path

from fastapi import HTTPException

try:  # mcp 2.x：FastMCP 改名为 MCPServer，用法相同
    from mcp.server.mcpserver import MCPServer as Server
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as Server

_args = sys.argv[1:]  # tools_server 会把第一个参数当数据目录，先把参数取走再导入它
sys.argv = sys.argv[:1]
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lab03"))
import tools_server as ts  # noqa: E402
sys.argv = sys.argv[:1] + _args


def call(fn, **kw):
    """把 HTTP 的 404 转成模型看得懂的错误对象，而不是让工具调用直接崩掉。"""
    try:
        return fn(**kw)
    except HTTPException as e:
        return {"error": e.detail, "retryable": False}


mcp = Server("lab-mcp", instructions="私域复购运营的只读工具：查画像、查订单、查工单、查会话、查活动、查今日名单。全部只读。")


@mcp.tool()
def users_profile(member_id: str) -> dict:
    """查询会员等级、城市、偏好类目、距上次购买天数、上次触达结果。诊断开始时先调用它了解基本情况。"""
    return call(ts.users_profile, member_id=member_id)


@mcp.tool()
def orders_recent(member_id: str, limit: int = 5) -> dict:
    """查询最近 N 笔已支付订单的日期、品类、金额及客单趋势。limit 默认 5，最大 20。"""
    return call(ts.orders_recent, member_id=member_id, limit=limit)


@mcp.tool()
def tickets_by_member(member_id: str) -> dict:
    """查询会员的投诉与客服工单：类型、时间、状态、摘要。没有工单时返回空列表。"""
    return call(ts.tickets_by_member, member_id=member_id)


@mcp.tool()
def chats_by_member(member_id: str) -> dict:
    """查询会员的企微会话要点，最多 10 条。会员没有企微关系时返回提示。"""
    return call(ts.chats_by_member, member_id=member_id)


@mcp.tool()
def campaigns_active(on_date: str = "") -> dict:
    """查询某段时间内进行中或已结束的活动及规则。on_date 格式 YYYY-MM-DD，留空为今天。"""
    return call(ts.campaigns_active, on_date=on_date or None)


@mcp.tool()
def touchable_today(limit: int = 20) -> dict:
    """查询今日可触达的沉睡用户名单。limit 默认 20，最大 240。"""
    return call(ts.touchable_today, limit=limit)


async def selftest():
    tools = await mcp.list_tools()
    print("tools:", ", ".join(t.name for t in tools))
    for mid in ("M0042", "M9999"):
        r = await mcp.call_tool("users_profile", {"member_id": mid})
        text = r[0].text if isinstance(r, list) else r.content[0].text
        print(f"users_profile {mid}:", text[:120])


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        asyncio.run(selftest())
    elif len(sys.argv) > 1 and sys.argv[1] == "streamable":
        mcp.run(transport="streamable-http")
    else:
        mcp.run(transport="sse")
