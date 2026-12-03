"""
Lab 03 D 部分（选做）：用 LangGraph 重写 C 部分的循环。
同一个模型、同一组工具、同一条系统提示（直接从 agent_loop.py 导入），
区别只在“谁来管循环”：C 部分是你自己写 for 循环，这里是状态图。

对应关系（看代码时对照）：
    State.messages         ↔ Dify Agent 节点的上下文 / LangGraph 的 checkpointer 负责持久化
    think 节点 + act 节点  ↔ ReAct 的一轮：想、做
    route（条件边）        ↔ 模型决定下一步：调工具还是结束
    刹车                   ↔ 步数 / 预算在 think 里判断，重复调用在 act 里判断
    review 节点的 interrupt ↔ Dify 人工审批节点：暂停等人，恢复后继续

准备：
    pip install langgraph openai
    设置 OPENAI_BASE_URL / OPENAI_API_KEY / MODEL（同 C 部分）

运行：
    python agent_langgraph.py M0042
跑完会停在 review 节点等人审批；在同一个 Python 会话里用 Command(resume="ok") 恢复（见文件末尾示例）。
"""
import json
import os
import sys
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.messages.utils import convert_to_openai_messages
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command, interrupt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent_loop import FUNCS, MAX_STEPS, MAX_TOKENS, SYSTEM, TOOLS_SPEC, client, MODEL  # noqa: E402


class State(TypedDict):
    messages: Annotated[list, add_messages]  # add_messages：追加而不是覆盖
    steps: int
    tokens: int
    stopped: str


def think(state: State):
    """模型看当前上下文，决定调工具还是下结论。两个刹车在这里。"""
    resp = client.chat.completions.create(
        model=MODEL, messages=convert_to_openai_messages(state["messages"]), tools=TOOLS_SPEC, temperature=0.2
    )
    m = resp.choices[0].message
    steps, tokens = state["steps"] + 1, state["tokens"] + resp.usage.total_tokens
    stopped = state["stopped"]  # 上一轮 act 标记的刹车不能在这里被清掉
    if tokens > MAX_TOKENS:
        stopped = "budget"
    elif steps >= MAX_STEPS and m.tool_calls:
        stopped = "max_steps"
    print(f"[{steps:>2}] {'tool_calls' if m.tool_calls else 'final'}  tokens={tokens}")
    # OpenAI SDK 的消息对象转成 LangGraph 的 AIMessage，tool_calls 的参数从字符串解析成字典
    calls = [{"id": c.id, "name": c.function.name, "args": json.loads(c.function.arguments or "{}")} for c in (m.tool_calls or [])]
    return {"messages": [AIMessage(content=m.content or "", tool_calls=calls)], "steps": steps, "tokens": tokens, "stopped": stopped}


def act(state: State):
    """执行模型要求的工具调用，结果追加进上下文。第三个刹车：重复调用。"""
    last = state["messages"][-1]
    seen = {(m.name, m.content) for m in state["messages"] if isinstance(m, ToolMessage)}
    out, stopped = [], ""
    for call in last.tool_calls:
        try:
            result = json.dumps(FUNCS[call["name"]](**call["args"]), ensure_ascii=False)
        except Exception as e:
            result = json.dumps({"error": str(e), "hint": "检查参数后重试"}, ensure_ascii=False)
        if (call["name"], result) in seen:  # 同工具同结果又来一次：模型没读懂上一次的返回
            stopped = "repeat_call"
        seen.add((call["name"], result))
        out.append(ToolMessage(content=result, tool_call_id=call["id"], name=call["name"]))
    return {"messages": out, "stopped": stopped}


def route(state: State):
    if state["stopped"]:
        return END
    return "act" if getattr(state["messages"][-1], "tool_calls", None) else "review"


def review(state: State):
    """人工审批：停在这里，等人在环路里说一句。恢复后把结果原样返回。"""
    verdict = interrupt({"question": "诊断和方案如下，通过请回复 ok", "result": state["messages"][-1].content})
    return {"messages": [{"role": "user", "content": f"[审批结果] {verdict}"}], "stopped": "" if verdict == "ok" else "rejected"}


builder = StateGraph(State)
builder.add_node("think", think)
builder.add_node("act", act)
builder.add_node("review", review)
builder.add_edge(START, "think")
builder.add_conditional_edges("think", route, {"act": "act", "review": "review", END: END})
builder.add_edge("act", "think")
builder.add_conditional_edges("act", lambda s: END if s["stopped"] else "think", {"think": "think", END: END})
builder.add_edge("review", END)
graph = builder.compile(checkpointer=MemorySaver())  # checkpointer = 跨步骤记住状态，也是 interrupt 能停下来的前提


def run(member_id: str, thread_id: str = "lab03-d"):
    config = {"configurable": {"thread_id": thread_id}}
    init = {"messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": f"诊断会员 {member_id} 为什么不再购买，并给出挽回方案。"}],
            "steps": 0, "tokens": 0, "stopped": ""}
    final = graph.invoke(init, config, debug=False)
    print(f"\n结束：{final['steps']} 步，{final['tokens']} token，stopped={final['stopped'] or '-'}")
    print(final["messages"][-1].content)
    return final


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "M0042")

# 审批恢复的写法（在 Python 会话里接着跑，thread_id 要相同）：
#     from langgraph.types import Command
#     graph.invoke(Command(resume="ok"), {"configurable": {"thread_id": "lab03-d"}})
