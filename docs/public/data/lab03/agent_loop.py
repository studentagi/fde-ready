"""
Lab 03 C 部分：手写一个 Agent 循环。
和 Dify Agent 节点做同一件事，但每一行都看得见：想 → 做 → 看，以及四个刹车里的两个（步数、预算）。

准备：
    pip install openai
    设置环境变量（任选一家 OpenAI 兼容的国产模型）：
        OPENAI_BASE_URL  例如 https://api.deepseek.com/v1
        OPENAI_API_KEY   你的 Key
        MODEL            例如 deepseek-chat

运行（先启动 tools_server.py 不需要，这里直接调用它的函数）：
    python agent_loop.py M0042
"""
import json
import os
import sys

from openai import OpenAI

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_server as ts  # noqa: E402  工具就是普通的 Python 函数

client = OpenAI()  # 读 OPENAI_API_KEY / OPENAI_BASE_URL
MODEL = os.environ.get("MODEL", "deepseek-chat")

SYSTEM = """你是私域运营的诊断助手。根据工具返回的事实判断用户流失原因，并给出挽回方案。
规则：
- 只陈述工具返回的事实，不推测没有查到的内容
- 方案中的券面额不超过 30 元；用户有未解决的投诉时不发券
- 不承诺任何功效；话术不超过 80 字
- 信息不足以判断时，明确写出"待确认"，不要编造
信息足够时直接输出最终结果，不再调用工具。最终结果为 JSON：
{"diagnosis": "...", "evidence": ["..."], "plan": {"action": "...", "coupon": 0, "message": "..."}}"""

# 工具 = 一个 Python 函数 + 一段给模型看的说明
TOOLS_SPEC = [
    {"type": "function", "function": {
        "name": "users_profile",
        "description": "查询会员等级、城市、偏好类目、距上次购买天数、上次触达结果。诊断开始时先调用它了解基本情况。",
        "parameters": {"type": "object", "properties": {
            "member_id": {"type": "string", "description": "会员 ID，如 M0042"}},
            "required": ["member_id"]}}},
    {"type": "function", "function": {
        "name": "orders_recent",
        "description": "查询最近 N 笔已支付订单的日期、品类、金额及客单趋势。用于判断购买习惯是否变化。",
        "parameters": {"type": "object", "properties": {
            "member_id": {"type": "string", "description": "会员 ID"},
            "limit": {"type": "integer", "description": "返回的订单数，默认 5，最大 20"}},
            "required": ["member_id"]}}},
    {"type": "function", "function": {
        "name": "tickets_by_member",
        "description": "查询会员的投诉与客服工单：类型、时间、状态、摘要。没有工单时返回空列表。",
        "parameters": {"type": "object", "properties": {
            "member_id": {"type": "string", "description": "会员 ID"}},
            "required": ["member_id"]}}},
    {"type": "function", "function": {
        "name": "chats_by_member",
        "description": "查询会员的企微会话要点，最多 10 条。会员没有企微关系时返回提示。",
        "parameters": {"type": "object", "properties": {
            "member_id": {"type": "string", "description": "会员 ID"}},
            "required": ["member_id"]}}},
    {"type": "function", "function": {
        "name": "campaigns_active",
        "description": "查询某段时间内进行中或已结束的活动及规则。",
        "parameters": {"type": "object", "properties": {
            "on_date": {"type": "string", "description": "查询日期 YYYY-MM-DD，默认今天"}},
            "required": []}}},
]
FUNCS = {
    "users_profile": lambda member_id: ts.users_profile(member_id=member_id),
    "orders_recent": lambda member_id, limit=5: ts.orders_recent(member_id=member_id, limit=limit),
    "tickets_by_member": lambda member_id: ts.tickets_by_member(member_id=member_id),
    "chats_by_member": lambda member_id: ts.chats_by_member(member_id=member_id),
    "campaigns_active": lambda on_date=None: ts.campaigns_active(on_date=on_date),
}

MAX_STEPS, MAX_TOKENS = 12, 30_000


def run(member_id: str):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"诊断会员 {member_id} 为什么不再购买，并给出挽回方案。"},
    ]
    tokens = 0
    for step in range(1, MAX_STEPS + 1):
        resp = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOLS_SPEC, temperature=0.2
        )
        tokens += resp.usage.total_tokens
        msg = resp.choices[0].message
        messages.append(msg)  # 模型这一轮的“想”

        if not msg.tool_calls:  # 没有工具调用 = 它认为可以下结论了
            print(f"\n完成：{step} 步，{tokens} token")
            print(msg.content)
            return {"steps": step, "tokens": tokens, "result": msg.content}

        if tokens > MAX_TOKENS:  # 刹车：预算
            print(f"\n预算用尽：{step} 步，{tokens} token，未得出结论")
            return {"steps": step, "tokens": tokens, "stopped": "budget"}

        for call in msg.tool_calls:  # “做”
            try:
                out = FUNCS[call.function.name](**json.loads(call.function.arguments or "{}"))
            except Exception as e:  # 工具出错也要回传一句能看懂的话
                out = {"error": str(e), "hint": "检查参数后重试"}
            print(f"[{step:>2}] {call.function.name}({call.function.arguments}) -> {len(json.dumps(out, ensure_ascii=False))} 字符")
            messages.append({"role": "tool", "tool_call_id": call.id,  # “看”
                             "content": json.dumps(out, ensure_ascii=False)})

    print(f"\n步数用尽：{MAX_STEPS} 步，{tokens} token，未得出结论")  # 刹车：步数
    return {"steps": MAX_STEPS, "tokens": tokens, "stopped": "max_steps"}


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "M0042")
