"""
Lab 05 B · 从请求级日志出三张表：当日运行表、成本日报、时延分布。

    python make_report.py                 # 当月日志
    python make_report.py --date 2026-12-02
"""
import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(__import__("os").environ.get("LOG_DIR", "logs"))


def load(month):
    path = LOG_DIR / f"runs-{month}.jsonl"
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.exists() else []


def pct(values, p):
    values = sorted(values)
    return values[min(len(values) - 1, int(len(values) * p))] if values else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    ap.add_argument("--month", default=datetime.now().strftime("%Y-%m"))
    a = ap.parse_args()
    rows = load(a.month)
    today = [r for r in rows if r.get("date") == a.date and r.get("scene") == "batch"]

    ok = [r for r in today if r["status"] == "ok"]
    failed = [r for r in today if r["status"] == "failed"]
    alerts = [r for r in today if r["status"] == "ALERT"]
    print(f"== 当日运行表 {a.date} ==")
    print(f"运行 {len(ok) + len(failed)}  成功 {len(ok)}  失败 {len(failed)}  失败率 {len(failed) / max(1, len(ok) + len(failed)):.0%}")
    if failed:
        print("失败原因：", dict(Counter(r.get("error") for r in failed)))
    for r in alerts:
        print("告警：", r.get("alert"), r.get("message"))

    month_ok = [r for r in rows if r.get("status") == "ok" and "cost" in r]
    print(f"\n== 成本日报 ==")
    print(f"当日 {sum(r['cost'] for r in ok):.2f} 元；本月累计 {sum(r['cost'] for r in month_ok):.2f} 元；日均 {sum(r['cost'] for r in month_ok) / max(1, datetime.now().day):.2f} 元")

    print(f"\n== 时延分布（本月）==")
    el = [r["elapsed_s"] for r in month_ok if "elapsed_s" in r]
    print(f"p50 {pct(el, 0.5)} 秒  p95 {pct(el, 0.95)} 秒")


if __name__ == "__main__":
    main()
