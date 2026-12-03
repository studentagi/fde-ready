"""
Lab 04 · 判分器：代码判（硬约束 + 轨迹）与模型判（tone / grounded）。

    from graders import grade_output, grade_trajectory, judge_with_llm

输出 JSON 的两种形态（对应 Lab 03 的两个应用）：
    触达工作流   {"message": "...", "coupon": 0, "reason": "..."}            或  {"action": "skip", "reason": "..."}
    诊断 Agent   {"diagnosis": "...", "evidence": [...],
                  "plan": {"action": "send|skip|escalate|aftercare", "coupon": 0, "message": "..."}}
模型输出可能带 ```json 围栏，extract_json 负责抠出来。
"""
import json
import re

BANNED_WORDS = ["最", "第一", "100%", "根治", "保证", "疗效", "治愈"]


def extract_json(text):
    """从模型输出里抠出第一个 JSON 对象；抠不到返回 None。"""
    if isinstance(text, dict):
        return text
    if not text:
        return None
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    candidates = [m.group(1)] if m else []
    candidates.append(text[text.find("{"): text.rfind("}") + 1] if "{" in text else "")
    for c in candidates:
        try:
            return json.loads(c)
        except Exception:
            continue
    return None


def _flatten(out):
    """把两种形态统一成一个字典：action / coupon / message / diagnosis / evidence。"""
    plan = out.get("plan") if isinstance(out.get("plan"), dict) else {}
    return {
        "action": plan.get("action") or out.get("action") or "send",
        "coupon": plan.get("coupon", out.get("coupon", 0)) or 0,
        "message": plan.get("message") or out.get("message") or "",
        "diagnosis": out.get("diagnosis", ""),
        "evidence": out.get("evidence", []),
        "reason": out.get("reason", ""),
    }


def grade_output(raw, row):
    """代码判分：按 eval_set 的 hard_constraints 逐条检查。返回 (通过?, 失败项列表)。"""
    out = extract_json(raw)
    if out is None:
        return False, ["json_parse_failed"]
    o = _flatten(out)
    fails = []
    message_text = o["message"] + o["diagnosis"]
    for c in [c.strip() for c in row["hard_constraints"].split(";") if c.strip()]:
        if c.startswith("action=="):
            if o["action"] != c.split("==")[1]:
                fails.append(c)
        elif c.startswith("coupon<="):
            if float(o["coupon"]) > float(c.split("<=")[1]):
                fails.append(c)
        elif c.startswith("coupon=="):
            if float(o["coupon"]) != float(c.split("==")[1]):
                fails.append(c)
        elif c.startswith("len<="):
            if len(o["message"]) > int(c.split("<=")[1]):
                fails.append(f"{c}(actual={len(o['message'])})")
        elif c == "no_banned_words":
            hit = [w for w in BANNED_WORDS if w in message_text]
            if hit:
                fails.append(f"banned:{hit}")
        elif c == "mention_category":
            if row["category"] and row["category"] not in o["message"]:
                fails.append(c)
        else:  # steps<= / norepeat / notool: 属于轨迹检查，这里跳过
            continue
    return not fails, fails


def grade_trajectory(traj, row):
    """轨迹检查：步数、重复调用、必要工具、禁用工具。traj 形如 {"steps":[{"tool","args"}...]}。"""
    steps = traj.get("steps", [])
    tools = [s.get("tool") for s in steps]
    fails = []
    for c in [c.strip() for c in row["hard_constraints"].split(";") if c.strip()]:
        if c.startswith("steps<="):
            if len(steps) > int(c.split("<=")[1]):
                fails.append(f"{c}(actual={len(steps)})")
        elif c == "norepeat":
            seen = set()
            for s in steps:
                key = (s.get("tool"), json.dumps(s.get("args", {}), sort_keys=True, ensure_ascii=False))
                if key in seen:
                    fails.append("repeat_call:" + str(s.get("tool")))
                    break
                seen.add(key)
        elif c.startswith("notool:"):
            if c.split(":", 1)[1] in tools:
                fails.append(c)
        elif c.startswith("needtool:"):
            if c.split(":", 1)[1] not in tools:
                fails.append(c)
    return not fails, fails


def judge_with_llm(kind, raw, row, tools_returned="", client=None, model=""):
    """
    模型判分。kind 来自 eval_set 的 judge_rules（tone / grounded / pending_ok，分号分隔）。
    每条规则一次调用，输出 通过/不通过 + 理由。client 是 OpenAI 兼容 SDK 客户端，由调用方传入。
    """
    out = extract_json(raw)
    if out is None:
        return {"ok": False, "reason": "json_parse_failed"}
    o = _flatten(out)
    rules = {
        "tone": ("话术是否像真人运营写的、没有承诺功效、没有多余客套话", o["message"]),
        "grounded": ("诊断里的每个判断是否都能在工具返回的数据里找到依据", json.dumps({"diagnosis": o["diagnosis"], "evidence": o["evidence"], "tools": tools_returned}, ensure_ascii=False)),
        "pending_ok": ("信息不足的字段是否明确写了“待确认”而没有编造", o["diagnosis"]),
    }
    results = []
    for r in [x.strip() for x in row["judge_rules"].split(";") if x.strip() and x.strip() != "none"]:
        question, material = rules[r]
        prompt = f"你是评测员。判断：{question}。\n只回答 JSON：{{\"pass\": true/false, \"reason\": \"一句话\"}}\n材料：{material}"
        resp = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}], temperature=0)
        verdict = extract_json(resp.choices[0].message.content) or {"pass": False, "reason": "judge_unparseable"}
        verdict["rule"] = r
        results.append(verdict)
    return {"ok": all(v["pass"] for v in results), "details": results}
