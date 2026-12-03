"""
不依赖 fastapi 的自检：用桩模块导入 tools_server，对五个工具各调一次，确认返回结构正确、数字与数据段一致。
运行：.venv\\Scripts\\python.exe scripts\\test-lab03-tools.py
"""
import csv
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs" / "public" / "data"


class _Q:
    def __init__(self, default=None, **kw):
        self.default = default


# 桩：让 tools_server 在没装 fastapi 的环境里也能导入
fastapi = types.ModuleType("fastapi")
fastapi.FastAPI = lambda **kw: types.SimpleNamespace(add_middleware=lambda *a, **k: None, get=lambda *a, **k: (lambda f: f))
fastapi.HTTPException = type("HTTPException", (Exception,), {"__init__": lambda self, status_code=None, detail=None: Exception.__init__(self, detail)})
fastapi.Query = _Q
cors = types.ModuleType("fastapi.middleware.cors")
cors.CORSMiddleware = object
mw = types.ModuleType("fastapi.middleware")
sys.modules.update({"fastapi": fastapi, "fastapi.middleware": mw, "fastapi.middleware.cors": cors})
sys.modules["pydantic"] = types.ModuleType("pydantic")
sys.modules["pydantic"].BaseModel = object

sys.path.insert(0, str(DATA / "lab03"))
import tools_server as ts  # noqa: E402

# 挑一个有订单且有企微会话的会员
with open(DATA / "users.csv", newline="", encoding="utf-8") as f:
    users = list(csv.DictReader(f))
with open(DATA / "orders.csv", newline="", encoding="utf-8") as f:
    orders = list(csv.DictReader(f))
wecom_ids = {u["wecom_external_id"] for u in users if u["wecom_external_id"]}
with open(DATA / "wecom_chats.csv", newline="", encoding="utf-8") as f:
    chat_ids = {r["wecom_external_id"] for r in csv.DictReader(f)}
by_member = {}
for o in orders:
    by_member.setdefault(o["member_id"], []).append(o)
target = next(
    u["member_id"] for u in users
    if len(by_member.get(u["member_id"], [])) >= 3 and u["wecom_external_id"] in chat_ids
)
print("测试会员:", target)

p = ts.users_profile(member_id=target)
assert p["last_order_days_ago"] >= 0 and p["top_category"], p
print("profile:", json.dumps(p, ensure_ascii=False)[:160])

o = ts.orders_recent(member_id=target, limit=5)
assert len(o["orders"]) >= 3 and o["amount_trend"] in ("up", "down", "flat", "insufficient_data"), o
print("orders:", o["amount_trend"], [x["amount"] for x in o["orders"]])

t = ts.tickets_by_member(member_id=target)
assert isinstance(t["tickets"], list) and "open_count" in t, t
print("tickets:", len(t["tickets"]), "open:", t["open_count"])

c = ts.chats_by_member(member_id=target)
assert c["message_count"] > 0 and len(c["messages"]) <= 10, c
print("chats:", c["message_count"], "returned:", len(c["messages"]))

k = ts.campaigns_active(on_date=None)
assert len(k["campaigns"]) == 2, k
print("campaigns:", [x["name"] for x in k["campaigns"]])

if (DATA / "user_360.csv").exists():
    l = ts.touchable_today(limit=20)
    assert 0 < len(l["users"]) <= 20 and l["count"] >= len(l["users"]), l
    print("touchable_today:", l["count"], "returned:", len(l["users"]))
else:
    print("touchable_today: 跳过（未找到 user_360.csv）")

try:
    ts.users_profile(member_id="member_9999")
    raise SystemExit("应当抛出 404")
except Exception as e:
    assert "未找到会员" in str(e), e
print("not-found ok")
print("ALL OK")
