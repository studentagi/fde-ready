"""
Lab 05 C · 企微审批回调的 mock：接收“审批结果”，算通过率，写 approvals.jsonl。
真实的企微应用会把审批结果推给回调地址；Lab 里用这个代替，不依赖企微权限。

    python wecom_mock.py                 # 监听 0.0.0.0:8090
    curl -X POST http://127.0.0.1:8090/approval -H "Content-Type: application/json" \
         -d '{"date":"2026-12-02","member_hash":"9f2e","verdict":"approved"}'
    curl http://127.0.0.1:8090/approval/rate            # 今天的通过率
"""
import json
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="WeCom approval mock")
LOG = Path("logs/approvals.jsonl")


class Approval(BaseModel):
    date: str = ""
    member_hash: str
    verdict: str  # approved | edited | rejected
    reason: str = ""


@app.post("/approval")
def receive(a: Approval):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    rec = a.model_dump()
    rec.setdefault("date", None)
    rec["date"] = rec["date"] or datetime.now().strftime("%Y-%m-%d")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return {"ok": True}


@app.get("/approval/rate")
def rate(date: str = ""):
    date = date or datetime.now().strftime("%Y-%m-%d")
    rows = [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines()] if LOG.exists() else []
    today = [r for r in rows if r["date"] == date]
    n = len(today)
    return {"date": date, "total": n,
            "approved": sum(r["verdict"] == "approved" for r in today),
            "edited": sum(r["verdict"] == "edited" for r in today),
            "rejected": sum(r["verdict"] == "rejected" for r in today),
            "direct_send_rate": round(sum(r["verdict"] == "approved" for r in today) / n, 3) if n else None,
            "reject_reasons": [r["reason"] for r in today if r["verdict"] == "rejected" and r["reason"]]}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8090)
