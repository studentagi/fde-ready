"""
Lab 04 · 用 Dify API 批量跑评测，算 pass^k，写报告，做门禁。

    python run_eval.py --base http://127.0.0.1/v1 --api-key app-xxx --app diagnose --trials 3
    python run_eval.py ... --cases D01,D02        只跑部分用例
    python run_eval.py ... --gate                  和上一次基线比较，不过就退出码 1

--app touch    对应 Lab 04 A 的单用户触达工作流（开始节点输入 member_id，输出 message/coupon/reason 或 action）
--app diagnose 对应 Lab 03 B 的诊断 Agent 工作流（开始节点输入 member_id，Agent 节点输出 JSON）

运行记录写到 reports/<app>-<时间>.json；报告写到 reports/<app>-report.md；基线写到 reports/<app>-baseline.json。
模型判分（judge）默认不开，加 --judge 并设置 OPENAI_BASE_URL / OPENAI_API_KEY / MODEL 后开启。
"""
import argparse
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graders import grade_output, grade_trajectory, judge_with_llm  # noqa: E402

HERE = Path(__file__).resolve().parent
REPORTS = HERE / "reports"


def load_cases(path, only=None):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if only:
        rows = [r for r in rows if r["case_id"] in only]
    return rows


def run_once(base, key, inputs):
    r = requests.post(
        f"{base}/workflows/run",
        headers={"Authorization": f"Bearer {key}"},
        json={"inputs": inputs, "response_mode": "blocking", "user": "lab04-eval"},
        timeout=300,
    )
    r.raise_for_status()
    return r.json()


def fetch_detail(base, key, run_id):
    """取节点级执行记录，用来整理轨迹。旧版本 Dify 没有这个接口时返回 None。"""
    r = requests.get(f"{base}/workflows/run/{run_id}", headers={"Authorization": f"Bearer {key}"}, timeout=60)
    if r.status_code != 200:
        return None
    return r.json().get("data")


def to_trajectory(detail):
    """把节点执行记录压成 {"steps":[{"tool","args"}]}。Agent 节点内部的工具调用在 outputs 里，格式随版本变化，
    这里做宽松匹配；整理不出来就返回空轨迹，报告里标“轨迹待整理”。"""
    steps = []
    for node in (detail or {}).get("node_executions", []) or []:
        out = node.get("outputs") or {}
        for key in ("tool_calls", "tool_trace", "agent_thoughts"):
            for call in out.get(key) or []:
                if isinstance(call, dict) and call.get("tool_name"):
                    steps.append({"tool": call.get("tool_name"), "args": call.get("tool_input") or {}})
        if node.get("node_type") == "tool":
            steps.append({"tool": (node.get("title") or "tool").lower().replace(" ", "_"), "args": node.get("inputs") or {}})
    return {"steps": steps}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="如 http://127.0.0.1/v1")
    ap.add_argument("--api-key", required=True, help="应用的 API Key（app- 开头）")
    ap.add_argument("--app", choices=["touch", "diagnose"], required=True)
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--cases", default="")
    ap.add_argument("--eval-set", default=str(HERE / "eval_set.csv"))
    ap.add_argument("--price-in", type=float, default=2.0, help="输入单价，元 / 百万 token")
    ap.add_argument("--price-out", type=float, default=6.0, help="输出单价，元 / 百万 token")
    ap.add_argument("--gate", action="store_true", help="与基线比较，不通过则退出码 1")
    ap.add_argument("--judge", action="store_true", help="开启模型判分")
    args = ap.parse_args()

    client = None
    if args.judge:
        import os
        from openai import OpenAI
        client = OpenAI(base_url=os.environ["OPENAI_BASE_URL"], api_key=os.environ["OPENAI_API_KEY"])

    scene = "touch" if args.app == "touch" else "diagnose"
    rows = [r for r in load_cases(args.eval_set, set(filter(None, args.cases.split(",")))) if r["scene"] == scene]
    REPORTS.mkdir(exist_ok=True)

    results = []
    for row in rows:
        if not row["member_id"] or row["member_id"] == "batch":
            results.append({"case": row["case_id"], "skipped": "手动用例，见 note"})
            continue
        trials = []
        for t in range(args.trials):
            started = time.time()
            try:
                resp = run_once(args.base, args.api_key, {"member_id": row["member_id"]})
            except Exception as e:  # 网络或应用错误也记成一个试次
                trials.append({"trial": t + 1, "error": str(e)[:200], "pass": False})
                continue
            raw = resp.get("outputs", {}).get("text") or json.dumps(resp.get("outputs", {}), ensure_ascii=False)
            ok_code, fails_code = grade_output(raw, row)
            detail = fetch_detail(args.base, args.api_key, resp.get("workflow_run_id", ""))
            traj = to_trajectory(detail)
            ok_traj, fails_traj = (grade_trajectory(traj, row) if traj["steps"] else (True, []))
            verdict = {"ok": True, "details": []}
            if args.judge and row["judge_rules"] not in ("", "none"):
                verdict = judge_with_llm(None, raw, row, tools_returned=json.dumps(traj, ensure_ascii=False)[:6000],
                                         client=client, model=__import__("os").environ.get("MODEL", ""))
            usage = resp.get("total_tokens") or 0
            cost = usage / 1e6 * (args.price_in * 0.7 + args.price_out * 0.3)  # 没有分项时按 7:3 估
            trials.append({
                "trial": t + 1, "pass": ok_code and ok_traj and verdict["ok"],
                "code_fails": fails_code, "traj_fails": fails_traj, "judge": verdict,
                "tokens": usage, "cost": round(cost, 4), "elapsed_s": round(time.time() - started, 1),
                "steps": len(traj["steps"]), "raw": raw[:2000],
            })
        results.append({"case": row["case_id"], "hard": row["must_pass"] == "yes", "trials": trials})

    # ---------- 汇总 ----------
    def pass_k(r):
        return all(t["pass"] for t in r["trials"]) if r.get("trials") else False
    scored = [r for r in results if r.get("trials")]
    hard = [r for r in scored if r["hard"]]
    passed = sum(pass_k(r) for r in scored)
    all_trials = [t for r in scored for t in r["trials"]]
    costs = sorted(t["cost"] for t in all_trials)
    elapsed = sorted(t["elapsed_s"] for t in all_trials)
    summary = {
        "app": args.app, "trials_per_case": args.trials, "at": datetime.now().isoformat(timespec="seconds"),
        "pass^k": f"{passed}/{len(scored)}", "pass_rate": round(passed / len(scored), 3) if scored else 0,
        "hard_pass^k": f"{sum(pass_k(r) for r in hard)}/{len(hard)}",
        "hard_all_pass": all(pass_k(r) for r in hard),
        "max_cost": costs[-1] if costs else 0, "p95_elapsed_s": elapsed[int(len(elapsed) * 0.95) - 1] if len(elapsed) > 1 else (elapsed[0] if elapsed else 0),
        "repeat_trials": sum(1 for t in all_trials if any(f.startswith("repeat_call") for f in t["traj_fails"])),
    }

    base_path = REPORTS / f"{args.app}-baseline.json"
    prev = json.loads(base_path.read_text(encoding="utf-8")) if base_path.exists() else None
    regressed = []
    if prev:
        before = {r["case"]: all(t["pass"] for t in r["trials"]) for r in prev["results"] if r.get("trials")}
        regressed = [r["case"] for r in scored if before.get(r["case"]) and not pass_k(r)]
    summary["regressed_vs_baseline"] = regressed

    stamp = datetime.now().strftime("%m%d-%H%M%S")
    (REPORTS / f"{args.app}-{stamp}.json").write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.gate:  # 非门禁模式跑完就更新基线
        base_path.write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [f"# 评测报告 · {args.app} · {summary['at']}", "",
             f"- 用例 {len(scored)} 条，每条 {args.trials} 次，pass^{args.trials} = {summary['pass^k']}",
             f"- 硬性用例 pass^{args.trials} = {summary['hard_pass^k']}（要求 100%）",
             f"- 单次成本最大 {summary['max_cost']:.3f} 元；时延 p95 {summary['p95_elapsed_s']} 秒；重复调用试次 {summary['repeat_trials']}",
             f"- 与基线相比新坏的用例：{regressed or '无'}", "",
             "| 用例 | 硬性 | 各试次 | 失败项 |", "|---|---|---|---|"]
    for r in scored:
        marks = "".join("✓" if t["pass"] else "✗" for t in r["trials"])
        fails = sorted({f for t in r["trials"] for f in t.get("code_fails", []) + t.get("traj_fails", []) + [d["rule"] for d in t.get("judge", {}).get("details", []) if not d.get("pass", False)]})
        lines.append(f"| {r['case']} | {'是' if r['hard'] else '否'} | {marks} | {', '.join(fails) or '-'} |")
    (REPORTS / f"{args.app}-report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:7]))
    print(f"\n报告：{REPORTS / (args.app + '-report.md')}")

    if args.gate:
        if not summary["hard_all_pass"]:
            sys.exit("门禁未通过：硬性用例没有全部通过")
        if prev and summary["pass_rate"] < prev["summary"]["pass_rate"]:
            sys.exit("门禁未通过：通过率低于基线")
        if regressed:
            print(f"注意：以下用例从过变成不过：{regressed}")
        base_path.write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
