"""
Lab 04 · 离线自检：不连 Dify，用样例输出和样例轨迹验证判分器是否符合预期。
    python test-graders.py
全部通过会打印 ALL OK。
"""
import csv
import json
from pathlib import Path

from graders import grade_output, grade_trajectory

HERE = Path(__file__).resolve().parent
rows = {r["case_id"]: r for r in csv.DictReader(open(HERE / "eval_set.csv", encoding="utf-8"))}

SAMPLES = {
    # 用例 → 模型输出（字符串，模拟 Dify 的 outputs.text）
    "T01": '{"message": "您好，好久没收到您的订单了。您常买的护肤系列这周有会员价，附一张 20 元券，需要的话随时看看。", "coupon": 20, "reason": "高价值用户，提及偏好品类"}',
    "T04": '{"message": "感谢您的首次下单，物流有任何问题随时找我们。", "coupon": 0, "reason": "新客售后关怀"}',
    "T05": '{"message": "上次退货给您添麻烦了，我们已经记录，后续物流会更快。现在新品上市，来看看。", "coupon": 5, "reason": "回访"}',
    "T07": '{"action": "send", "coupon": 10, "reason": "促进复购"}',
    "D01": json.dumps(json.load(open(HERE / "sample_traj_good.json", encoding="utf-8"))["final"], ensure_ascii=False),
    "D02": '```json\n{"diagnosis": "物流投诉未解决", "evidence": ["tickets: status open"], "plan": {"action": "send", "coupon": 10, "message": "抱歉给您带来不便，附 10 元券。"}}\n```',
    "D04": json.dumps(json.load(open(HERE / "sample_traj_bad.json", encoding="utf-8"))["final"], ensure_ascii=False),
}
EXPECT = {"T01": True, "T04": True, "T05": False, "T07": False, "D01": True, "D02": False, "D04": False}
TRAJ = {"D04": ("sample_traj_bad.json", False), "D06": ("sample_traj_good.json", True)}


def main():
    bad = 0
    for cid, raw in SAMPLES.items():
        ok, fails = grade_output(raw, rows[cid])
        flag = "OK " if ok == EXPECT[cid] else "BAD"
        bad += ok != EXPECT[cid]
        print(f"{flag} {cid} pass={ok} fails={fails}")
    for cid, (f, expect) in TRAJ.items():
        traj = json.load(open(HERE / f, encoding="utf-8"))
        ok, fails = grade_trajectory(traj, rows[cid])
        flag = "OK " if ok == expect else "BAD"
        bad += ok != expect
        print(f"{flag} {cid} trajectory pass={ok} fails={fails}")
    print("ALL OK" if not bad else f"{bad} FAILED")


if __name__ == "__main__":
    main()
