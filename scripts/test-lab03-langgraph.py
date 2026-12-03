"""离线自检：用假模型跑一遍 LangGraph 版循环，不调真实 API。"""
import json
import os
import sys
import types

os.environ.setdefault("OPENAI_API_KEY", "sk-test")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "public", "data", "lab03"))
import agent_langgraph as ag  # noqa: E402


class _Msg:
    def __init__(self, tool_calls=None, content=None):
        self.tool_calls = [types.SimpleNamespace(id=c["id"], function=types.SimpleNamespace(name=c["name"], arguments=json.dumps(c["args"]))) for c in (tool_calls or [])]
        self.content = content


class _Resp:
    def __init__(self, msg):
        self.choices = [types.SimpleNamespace(message=msg)]
        self.usage = types.SimpleNamespace(total_tokens=100)


class FakeClient:
    def __init__(self):
        self.chat = types.SimpleNamespace(completions=self)
        self.n = 0

    def create(self, **kw):
        self.n += 1
        if self.n == 1:
            return _Resp(_Msg(tool_calls=[{"name": "users_profile", "args": {"member_id": "M0042"}, "id": "c1"}]))
        if self.n == 2:  # 重复同一调用 → 应触发 repeat_call 刹车
            return _Resp(_Msg(tool_calls=[{"name": "users_profile", "args": {"member_id": "M0042"}, "id": "c2"}]))
        return _Resp(_Msg(content=json.dumps({"diagnosis": "ok"})))


ag.client = FakeClient()
final = ag.graph.invoke({"messages": [{"role": "user", "content": "x"}], "steps": 0, "tokens": 0, "stopped": ""},
                        {"configurable": {"thread_id": "t"}}, debug=False)
print("stopped =", final["stopped"], "steps =", final["steps"])
for m in final["messages"]:
    print(" ", type(m).__name__, getattr(m, "name", ""), str(m.content)[:50])
assert final["stopped"] == "repeat_call", "重复调用刹车未触发"
print("ALL OK")
