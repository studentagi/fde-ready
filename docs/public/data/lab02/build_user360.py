"""
Lab 02 · A 部分：从模拟数据构建用户 360 标签表
运行：python build_user360.py <数据目录>（默认 ./data）
依赖：pip install pandas
"今天" 固定为 2026-12-01，与数据集一致。
"""
import sys
from pathlib import Path

import pandas as pd

TODAY = pd.Timestamp("2026-12-01")
data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")

# ---------- 1. 读取 ----------
users = pd.read_csv(data_dir / "users.csv", dtype=str).fillna("")
orders = pd.read_csv(data_dir / "orders.csv", dtype={"member_id": str, "sku_id": str})
orders["amount"] = orders["amount"].astype(float)
orders["order_date"] = pd.to_datetime(orders["order_date"])
chats = pd.read_csv(data_dir / "wecom_chats.csv", dtype=str).fillna("")
tickets = pd.read_csv(data_dir / "tickets.csv", dtype=str)
tickets["created_at"] = pd.to_datetime(tickets["created_at"])
dnd = pd.read_csv(data_dir / "dnd.csv", dtype=str)

# ---------- 2. 身份映射：以 member_id 为基准 ID ----------
# 规则：phone_hash 与 member_id 一对一 → 高置信；一对多 → 取注册更早的账号为主账号，其余标记冲突
conflict = users.groupby("phone_hash")["member_id"].transform("count") > 1
identity = users.melt(
    id_vars=["member_id", "register_date"],
    value_vars=["phone_hash", "wecom_external_id", "unionid", "device_id"],
    var_name="id_type",
    value_name="id_value",
).query("id_value != ''")
identity["confidence"] = identity["id_type"].map(
    {"phone_hash": "high", "member_id": "high", "unionid": "high", "wecom_external_id": "medium", "device_id": "low"}
)
identity["one_id"] = identity["member_id"]
identity["is_conflict"] = identity["member_id"].map(conflict)
identity = identity[["one_id", "id_type", "id_value", "confidence", "is_conflict"]]
identity.to_csv(data_dir / "identity_map.csv", index=False)

# ---------- 3. 标签计算（口径写在注释里，上线时要进元数据表） ----------
paid = orders[orders["status"] == "paid"]

# 标签 1：沉睡 30 天 —— 最近一次已支付订单距今 ≥ 30 天
last_paid = paid.groupby("member_id")["order_date"].max().rename("last_paid_date")

# 标签 2：高价值 —— 近 180 天已支付金额 ≥ 1000 元
recent = paid[paid["order_date"] >= TODAY - pd.Timedelta(days=180)]
value_180d = recent.groupby("member_id")["amount"].sum().rename("paid_180d")

# 标签 3：偏好品类 —— 近 365 天已支付订单中金额占比最高的品类
cat = (
    paid[paid["order_date"] >= TODAY - pd.Timedelta(days=365)]
    .groupby(["member_id", "category"])["amount"].sum()
    .reset_index()
    .sort_values("amount", ascending=False)
    .drop_duplicates("member_id")
    .set_index("member_id")["category"]
    .rename("top_category")
)

# 标签 4：投诉风险 —— 近 7 天有 complaint 工单（工单按手机号记录，需要先关联到 member_id）
tickets_7d = tickets[(tickets["created_at"] >= TODAY - pd.Timedelta(days=7)) & (tickets["type"] == "complaint")]
complaint_phones = set(tickets_7d["phone_hash"])
# 注意：共用手机号的两个账号会同时被打上投诉标签——这正是 OneID 不通时的真实后果，Lab 里会让你看到
phone_to_member = users.drop_duplicates("phone_hash").set_index("phone_hash")["member_id"]
complaint_members = set(
    users.loc[users["phone_hash"].isin(complaint_phones), "member_id"]
)

# 标签 5：免打扰 —— 企微 ID 在免打扰名单中
dnd_ids = set(dnd["wecom_external_id"])

# 标签 6：复购 —— 口径来自需求段：首单后 60 天内再次下单
first_order = paid.groupby("member_id")["order_date"].min().rename("first_order")
second_order = paid.groupby("member_id")["order_date"].nth(1).rename("second_order")
repurchase = ((second_order - first_order).dt.days <= 60).rename("repurchase_60d")

# ---------- 4. 汇总成用户 360 表 ----------
user360 = users.set_index("member_id")
user360 = user360.join([last_paid, value_180d, cat, repurchase])
user360["dormant_30d"] = (TODAY - user360["last_paid_date"]).dt.days >= 30
user360["high_value"] = user360["paid_180d"] >= 1000
user360["complaint_7d"] = user360.index.isin(complaint_members)
user360["dnd"] = user360["wecom_external_id"].isin(dnd_ids)
user360["touchable"] = ~(user360["complaint_7d"] | user360["dnd"])  # 需求段用例 7 / 8 的自动判定

# 一人多号：冲突账号不进入触达
dups = users[conflict].set_index("member_id").index
user360["is_conflict"] = user360.index.isin(dups)
user360["touchable"] &= ~user360["is_conflict"]

out_cols = [
    "phone_hash", "wecom_external_id", "member_level", "city",
    "last_paid_date", "paid_180d", "top_category", "repurchase_60d",
    "dormant_30d", "high_value", "complaint_7d", "dnd", "is_conflict", "touchable",
]
user360[out_cols].reset_index().to_csv(data_dir / "user_360.csv", index=False)

# ---------- 5. 自检：对照需求段用例 ----------
print("用户数:", len(user360))
print("沉睡 30 天:", int(user360["dormant_30d"].sum()))
print("高价值:", int(user360["high_value"].sum()))
print("7 天内投诉:", int(user360["complaint_7d"].sum()))
print("免打扰:", int(user360["dnd"].sum()))
print("一人多号冲突:", int(user360["is_conflict"].sum()))
print("可触达:", int(user360["touchable"].sum()))
print("用例 7 验证 —— 投诉且可触达的人数（应为 0）:", int((user360["complaint_7d"] & user360["touchable"]).sum()))
print("用例 8 验证 —— 免打扰且可触达的人数（应为 0）:", int((user360["dnd"] & user360["touchable"]).sum()))
