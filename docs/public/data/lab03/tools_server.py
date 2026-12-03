"""
Lab 03 工具服务：给 Dify Agent 节点提供五个只读工具。

运行：
    pip install fastapi uvicorn
    python tools_server.py            # 默认读同目录上一级的 csv，端口 8000

在 Dify 里：工具 → 自定义工具 → 通过 OpenAPI 导入
    地址填 http://host.docker.internal:8000/openapi.json
    （Dify 跑在 Docker 里，127.0.0.1 指向容器自己，要用 host.docker.internal）

所有接口只读；会话原文只返回要点，不返回手机号。
"""
import csv
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(
    title="FDE.ready Lab03 Tools",
    description="复购诊断 Agent 的只读工具：查画像、查订单、查工单、查会话、查活动。",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

DATA_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
TODAY = date(2026, 12, 1)  # 模拟数据的“今天”，与数据段一致


def read_csv(name):
    with open(DATA_DIR / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


USERS = read_csv("users.csv")
ORDERS = read_csv("orders.csv")
TICKETS = read_csv("tickets.csv")
CHATS = read_csv("wecom_chats.csv")
PRODUCTS = {p["sku_id"]: p for p in read_csv("products.csv")}
USER360 = {}
_memory_path = DATA_DIR / "lab03" / "member_memory.json"
try:
    import json
    MEMORY = json.loads(_memory_path.read_text(encoding="utf-8")) if _memory_path.exists() else {}
except Exception:
    MEMORY = {}

# ---------- 索引 ----------
_users_by_phone = {u["phone_hash"]: u for u in USERS}
_orders_by_member = defaultdict(list)
for o in ORDERS:
    _orders_by_member[o["member_id"]].append(o)
_chats_by_wecom = defaultdict(list)
for c in CHATS:
    _chats_by_wecom[c["wecom_external_id"]].append(c)


def _member(member_id):
    for u in USERS:
        if u["member_id"] == member_id:
            return u
    raise HTTPException(status_code=404, detail=f"未找到会员 {member_id}，请确认 ID 格式为 M0042 这样的形式")


def _days_ago(d):
    return (TODAY - datetime.strptime(d, "%Y-%m-%d").date()).days


# ---------- 1. 画像 ----------
@app.get("/users_profile", operation_id="users_profile", summary="查询会员画像与上次触达结果")
def users_profile(member_id: str = Query(..., description="会员 ID，如 M0042")):
    """返回会员等级、城市、偏好类目、距上次购买天数、上次触达结果。用于诊断开始时了解用户基本情况。"""
    u = _member(member_id)
    orders = sorted(_orders_by_member[member_id], key=lambda o: o["order_date"], reverse=True)
    paid = [o for o in orders if o["status"] == "paid"]
    cat_amount = defaultdict(float)
    for o in paid:
        cat_amount[o["category"]] += float(o["amount"])
    top_cat = max(cat_amount.items(), key=lambda kv: kv[1])[0] if cat_amount else None
    mem = MEMORY.get(member_id, {})
    return {
        "member_id": member_id,
        "member_level": u["member_level"],
        "city": u["city"],
        "top_category": top_cat,
        "last_order_days_ago": _days_ago(paid[0]["order_date"]) if paid else None,
        "paid_orders_total": len(paid),
        "has_wecom": bool(u["wecom_external_id"]),
        "outreach_history": mem.get("outreach_history", []),
        "sensitive_to": mem.get("sensitive_to", []),
    }


# ---------- 2. 订单 ----------
@app.get("/orders_recent", operation_id="orders_recent", summary="查询会员最近 N 笔已支付订单及客单趋势")
def orders_recent(
    member_id: str = Query(..., description="会员 ID，如 M0042"),
    limit: int = Query(5, ge=1, le=20, description="返回的订单数，默认 5，最大 20"),
):
    """返回最近 N 笔已支付订单的日期、品类、金额，并给出客单趋势（上升/下降/平稳）。用于判断购买习惯是否变化。"""
    _member(member_id)
    paid = [o for o in _orders_by_member[member_id] if o["status"] == "paid"]
    paid.sort(key=lambda o: o["order_date"], reverse=True)
    recent = paid[:limit]
    amounts = [float(o["amount"]) for o in reversed(recent)]
    trend = "insufficient_data"
    if len(amounts) >= 3:
        first, last = sum(amounts[: len(amounts) // 2]) / (len(amounts) // 2), amounts[-1]
        trend = "down" if last < first * 0.7 else "up" if last > first * 1.3 else "flat"
    return {
        "member_id": member_id,
        "orders": [
            {"date": o["order_date"], "days_ago": _days_ago(o["order_date"]), "category": o["category"], "amount": float(o["amount"])}
            for o in recent
        ],
        "amount_trend": trend,
        "categories": sorted({o["category"] for o in recent}),
    }


# ---------- 3. 工单 ----------
@app.get("/tickets_by_member", operation_id="tickets_by_member", summary="查询会员的投诉与客服工单")
def tickets_by_member(member_id: str = Query(..., description="会员 ID，如 M0042")):
    """返回该会员的全部工单：类型、时间、状态、摘要。用于判断是否有未解决的服务问题。没有工单时返回空列表。"""
    u = _member(member_id)
    rows = [t for t in TICKETS if t["phone_hash"] == u["phone_hash"]]
    rows.sort(key=lambda t: t["created_at"], reverse=True)
    return {
        "member_id": member_id,
        "tickets": [
            {"type": t["type"], "created_at": t["created_at"], "status": t["status"], "summary": t["summary"]}
            for t in rows
        ],
        "open_count": sum(1 for t in rows if t["status"] != "resolved"),
    }


# ---------- 4. 会话 ----------
@app.get("/chats_by_member", operation_id="chats_by_member", summary="查询会员的企微会话要点")
def chats_by_member(member_id: str = Query(..., description="会员 ID，如 M0042")):
    """返回该会员企微会话的要点（时间、方向、内容），最多 10 条，按时间倒序。会员没有企微关系时返回提示。"""
    u = _member(member_id)
    if not u["wecom_external_id"]:
        return {"member_id": member_id, "messages": [], "note": "该会员没有企微好友关系，无法查询会话"}
    rows = sorted(_chats_by_wecom[u["wecom_external_id"]], key=lambda c: c["msg_time"], reverse=True)
    return {
        "member_id": member_id,
        "message_count": len(rows),
        "messages": [{"time": c["msg_time"], "direction": c["direction"], "content": c["content"][:80]} for c in rows[:10]],
    }


# ---------- 5. 活动 ----------
@app.get("/campaigns_active", operation_id="campaigns_active", summary="查询某段时间内的活动")
def campaigns_active(on_date: str | None = Query(None, description="查询日期，YYYY-MM-DD，默认今天")):
    """返回进行中的活动规则。模拟数据里只有两条活动，用于判断用户流失是否与活动有关。"""
    d = on_date or TODAY.isoformat()
    return {
        "date": d,
        "campaigns": [
            {"name": "双十一预售", "status": "ended", "period": "2026-10-20 ~ 2026-11-11", "rule": "满 299 减 50"},
            {"name": "年终会员日", "status": "active", "period": "2026-12-05 ~ 2026-12-12", "rule": "会员满 199 减 30"},
        ],
    }


# ---------- 0. 今日可触达名单（场景 A 用） ----------
@app.get("/touchable_today", operation_id="touchable_today", summary="查询今日可触达的沉睡用户名单")
def touchable_today(limit: int = Query(20, ge=1, le=240, description="返回的人数，默认 20，最大 240")):
    """返回今日可触达且沉睡 30 天以上的用户，含生成话术需要的字段。供触达建议工作流逐个生成话术。"""
    path = DATA_DIR / "user_360.csv"
    if not path.exists():
        return {"users": [], "note": "未找到 user_360.csv，请先完成 Lab 02 A 部分"}
    rows = [r for r in read_csv("user_360.csv") if r["touchable"] in ("True", "1", "true") and r["dormant_30d"] in ("True", "1", "true")]
    return {
        "date": TODAY.isoformat(),
        "count": len(rows),
        "users": [{"member_id": r["member_id"], "dormant": True, "high_value": r["high_value"] in ("True", "1", "true"),
                   "top_category": r["top_category"]} for r in rows[:limit]],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
