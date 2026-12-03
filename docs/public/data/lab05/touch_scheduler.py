"""
Lab 05 B · 触达调度服务：每天调一次 Dify 的触达工作流，按比例灰度，写请求级 JSON 日志，失败重试，超预算告警。

    python touch_scheduler.py --dry-run            # 不调 Dify，只算灰度名单、写一行演练日志
    python touch_scheduler.py                      # 调 Dify（需要 .env 里的 DIFY_BASE_URL / DIFY_TOUCH_KEY）
    python touch_scheduler.py --percent 30 --force  # 改灰度比例；--force 忽略“今天已跑过”

环境变量见 .env.example。日志写到 LOG_DIR/runs-YYYY-MM.jsonl，每行一个 JSON；make_report.py 从日志出三张表。
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

import requests

ENV = os.environ.get
LOG_DIR = Path(ENV("LOG_DIR", "logs"))
PRICE_IN, PRICE_OUT = float(ENV("PRICE_IN", 2)), float(ENV("PRICE_OUT", 6))
DAY_BUDGET = float(ENV("DAY_BUDGET", 20))
RETRY_DELAYS = (2, 4, 8)  # 最多 3 次；只重试网络错误和 5xx


def log(record):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    path = LOG_DIR / f"runs-{datetime.now():%Y-%m}.jsonl"
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def member_hash(member_id):
    return hashlib.sha256(member_id.encode()).hexdigest()[:12]


def gray_members(percent, csv_path):
    """按会员 ID 哈希取模决定是否纳入灰度：同一个人要么一直在、要么一直不在。"""
    rows = [r for r in csv.DictReader(open(csv_path, encoding="utf-8")) if r.get("touchable") == "True"]
    picked = [r["member_id"] for r in rows if int(member_hash(r["member_id"]), 16) % 100 < percent]
    return rows, picked


def already_ran_today(log_dir):
    today = datetime.now().strftime("%Y-%m-%d")
    path = log_dir / f"runs-{datetime.now():%Y-%m}.jsonl"
    if not path.exists():
        return False
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r.get("date") == today and r.get("scene") == "batch" and r.get("status") == "ok":
            return True
    return False


def call_dify(base, key, inputs, timeout):
    """调 Dify Workflow API（阻塞模式）。返回 (resp, error_code)。"""
    r = requests.post(f"{base}/workflows/run", headers={"Authorization": f"Bearer {key}"},
                      json={"inputs": inputs, "response_mode": "blocking", "user": "scheduler"},
                      timeout=timeout)
    if r.status_code >= 500:
        return None, "MODEL_ERROR" if "model" in r.text else "UPSTREAM_5XX"
    if r.status_code == 401:
        return None, "AUTH_FAILED"
    if r.status_code >= 400:
        return None, "INVALID_INPUT"
    return r.json(), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--percent", type=int, default=int(ENV("GRAY_PERCENT", 5)))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--csv", default="/app/data/user_360.csv" if Path("/app/data").exists() else "../user_360.csv")
    args = ap.parse_args()

    if not args.force and already_ran_today(LOG_DIR):  # 幂等：同一天不重复跑
        print("今天已经跑过，跳过（--force 可强制）")
        return

    rows, picked = gray_members(args.percent, args.csv)
    date = datetime.now().strftime("%Y-%m-%d")
    run_id = str(uuid.uuid4())[:12]
    base = {"ts": datetime.now().isoformat(timespec="seconds"), "run_id": run_id, "date": date,
            "scene": "batch", "gray_percent": args.percent, "candidates": len(rows), "selected": len(picked)}

    if args.dry_run:
        log({**base, "status": "dry-run", "cost": 0, "elapsed_s": 0})
        print(f"[dry-run] 灰度 {args.percent}%：候选 {len(rows)} 人，今天纳入 {len(picked)} 人，示例 {picked[:5]}")
        return

    started = time.time()
    resp, err = None, None
    for attempt, delay in enumerate((0,) + RETRY_DELAYS):
        time.sleep(delay)
        resp, err = call_dify(ENV("DIFY_BASE_URL", "http://127.0.0.1/v1"), ENV("DIFY_TOUCH_KEY", ""), {"limit": len(picked)}, 600)
        if err is None or err in ("AUTH_FAILED", "INVALID_INPUT"):  # 不可重试的错误直接停
            break
        print(f"第 {attempt + 1} 次调用失败：{err}")

    elapsed = round(time.time() - started, 1)
    if err:
        log({**base, "status": "failed", "error": err, "retryable": err not in ("AUTH_FAILED", "INVALID_INPUT"), "elapsed_s": elapsed})
        log({**base, "status": "ALERT", "alert": "BATCH_FAILED", "message": f"当天触达批次失败：{err}，请人工处理"})
        sys.exit(f"批次失败：{err}")

    usage = resp.get("total_tokens") or 0
    cost = round(usage / 1e6 * (PRICE_IN * 0.7 + PRICE_OUT * 0.3), 4)
    text = (resp.get("outputs") or {}).get("text") or ""
    rows_out = max(0, text.count("\n") - 1)  # Markdown 表格行数，粗略
    log({**base, "status": "ok", "dify_run_id": resp.get("workflow_run_id"), "model": ENV("MODEL", ""),
         "tokens": usage, "cost": cost, "elapsed_s": elapsed, "rows": rows_out})

    month_cost = sum(r.get("cost", 0) for r in
                     (json.loads(l) for l in open(LOG_DIR / f"runs-{datetime.now():%Y-%m}.jsonl", encoding="utf-8"))
                     if r.get("status") == "ok")
    if month_cost / max(1, datetime.now().day) > DAY_BUDGET * 1.3:  # 日成本告警
        log({**base, "status": "ALERT", "alert": "COST_OVER_BUDGET", "message": f"日均成本 {month_cost / datetime.now().day:.2f} 元，超过预算 130%"})
    print(f"[ok] {run_id}  灰度 {args.percent}%  纳入 {len(picked)} 人  {usage} token  {cost} 元  {elapsed}s")


if __name__ == "__main__":
    main()
