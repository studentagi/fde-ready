"""
Lab 05 选做 · 把 Lab 03 D 的 LangGraph Agent 包成 HTTP 服务。
和 Dify 里的诊断 Agent 是同一个能力，只是换了一种部署形态（代码框架自己跑）。

    uvicorn langgraph_api:app --host 0.0.0.0 --port 8010
    curl -X POST http://127.0.0.1:8010/diagnose -H "Content-Type: application/json" -d '{"member_id":"M0042"}'
"""
import os
import sys

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

sys.path.insert(0, "/app/lab03" if os.path.isdir("/app/lab03") else os.path.join(os.path.dirname(__file__), "..", "lab03"))
import agent_langgraph as ag  # noqa: E402

app = FastAPI(title="Diagnose Agent (LangGraph)")


class DiagnoseRequest(BaseModel):
    member_id: str
    approve: bool = True  # Lab 里默认自动通过审批；线上改成 interrupt 后等人


@app.post("/diagnose")
def diagnose(req: DiagnoseRequest):
    try:
        final = ag.run(req.member_id)
        if req.approve:
            from langgraph.types import Command
            final = ag.graph.invoke(Command(resume="ok"), {"configurable": {"thread_id": "lab03-d"}})
    except Exception as e:
        raise HTTPException(status_code=502, detail={"code": "MODEL_ERROR", "message": str(e)[:200], "retryable": True})
    return {"run_id": "local", "steps": final["steps"], "tokens": final["tokens"], "stopped": final["stopped"],
            "result": final["messages"][-1].content}
