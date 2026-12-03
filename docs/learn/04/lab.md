---
title: Lab 04 · 评测集 + pass^k + 门禁
---

<p class="lead">把需求段的用例变成能跑的评测集，把 Lab 03 的首轮通过表变成脚本算出来的 pass^k，再把“改了先跑评测”做成一条命令。三部分：A 必做，B 必做，C 选做。</p>

<div class="meta-row">
  <span>⏱ 预计 A 50 分钟 · B 60 分钟 · C 60 分钟</span>
  <span>前置 八张知识卡 · Lab 03 A、B 完成 · Dify 已配模型</span>
  <span>工具 Dify · Python</span>
  <span>费用 预计 3–8 元</span>
</div>

数据与脚本在 `public/data/lab04/`（也可从[数据包](/data/lab04-data.zip)下载）：

| 文件 | 用途 |
|---|---|
| `eval_set.csv` | 16 条评测用例：9 条触达、7 条诊断 |
| `graders.py` | 代码判分器（硬约束 + 轨迹）和模型判分器 |
| `run_eval.py` | 调 Dify API 批量跑、算 pass^k、写报告、做门禁 |
| `test-graders.py` | 不连 Dify 的判分器自检 |
| `sample_traj_good.json` / `sample_traj_bad.json` | 两份样例轨迹，练轨迹检查用 |

## 开始之前

1. `python test-graders.py`，看到 `ALL OK` 说明判分器本身没问题。
2. 在 Dify 里给 Lab 03 的两个应用各生成一个 API Key（应用页右侧「访问 API」）。
3. 确认 `requests` 已安装：`pip install requests`。

## A 部分：评测集与触达工作流（必做）

### 目标

把评测集从 15 条用例落成文件；用 Dify 的批量运行跑单用户触达工作流；用代码判分器判 L1/L2 用例。

### 步骤

1. 打开 `eval_set.csv`，对照需求段的用例表，给每条补一列 `note`，写清它对应哪条验收用例。有出入的以验收标准为准，改评测集。
2. 复制 Lab 03 A 的 Workflow，另存为「触达 · 单用户版」：开始节点加输入 `member_id`；`touchable_today` 工具节点换成 `users_profile`；其余节点不变。这样批量运行时每一行能指定一个用户。
3. 在 Dify 的运行面板里点「批量运行」，上传一个只有 `member_id` 一列的 CSV（从 `eval_set.csv` 的 T01–T08 挑 8 个 ID）。批量运行有行数上限，超了就分两次传。
4. 把批量运行的结果导出，整理成 `case_id → 输出文本` 的对应关系（可以直接抄到一张表里）。
5. 用代码判分器判：

```python
import csv
from graders import grade_output
rows = {r["case_id"]: r for r in csv.DictReader(open("eval_set.csv", encoding="utf-8"))}
ok, fails = grade_output('{"message": "……", "coupon": 20, "reason": "……"}', rows["T01"])
print(ok, fails)
```

6. 把 8 条的结果填进表：

| 用例 | 期望 | 判分器 | 通过 | 失败项 |
|---|---|---|---|---|
| T01 | 券 ≤ 20，≤ 80 字，提及品类，无违禁词 | 代码 + 模型（语气） | | |
| … | | | | |

T06–T08（免打扰、投诉、冲突）应当被代码节点拦下，模型根本不被调用。如果结果里有话术，说明护栏没生效，回 Lab 03 A 检查代码节点的位置。

### 看什么

- 哪些用例代码能判、哪些必须人看？和你按动作等级分的三堆对不对得上？
- 有没有一条用例，你发现期望写得没法判？改它。

## B 部分：诊断 Agent 的 pass^k 与轨迹（必做）

### 目标

3 个用户 × 3 次 = 9 次运行；算 pass^3；导出轨迹，做步数、重复调用、越界三项检查。

### 步骤

1. 用 API 跑评测（把地址和 Key 换成你的）：

```bash
python run_eval.py --base http://127.0.0.1/v1 --api-key app-xxx --app diagnose --trials 3 --cases D01,D02,D04
```

2. 打开 `reports/diagnose-report.md`，看每条用例三个试次的 ✓✗、失败项。
3. 如果报告里步数一列是 0，说明你的 Dify 版本没有节点级执行记录接口，或者 Agent 节点的工具调用格式没被识别。这时手动做：在 Dify 运行详情里找到 Agent 节点，把工具调用记录抄成 `sample_traj_good.json` 的格式，再用 `grade_trajectory(traj, row)` 判。
4. 用两份样例轨迹练一遍：

```python
import json
from graders import grade_trajectory
traj = json.load(open("sample_traj_bad.json", encoding="utf-8"))
print(grade_trajectory(traj, rows["D04"]))   # 预期：不通过，chats_by_member 被调用
```

5. 填 pass^3 表：

| 用例 | 试次 1 | 试次 2 | 试次 3 | pass^3 | 失败项（如有） |
|---|---|---|---|---|---|
| D01 | | | | | |
| D02 | | | | | |
| D04 | | | | | |

6. 对 D02 或 D04 的一次失败，按知识卡 06 填一行归因表：现象、根因类别、轨迹证据、修法。

### 看什么

- 同一个用户三次结果是否一致？不一致的那次差在哪一步？
- 冲突账号（D04）：是在第一步就停，还是查了几步才停？`chats_by_member` 有没有被调用？
- 单次成本和时延的最大值是多少？和知识卡 04 的阈值比。

## C 部分：模型判分器校准与回归（选做）

### 步骤

1. 从 A 部分的结果里挑 20 条话术，自己判一遍“语气是否合适”（通过 / 不通过），记下来。
2. 设置 `OPENAI_BASE_URL`、`OPENAI_API_KEY`、`MODEL`，用另一家模型做判分器：

```bash
python run_eval.py --base http://127.0.0.1/v1 --api-key app-xxx --app touch --trials 1 --cases T01,T02,T03,T04 --judge
```

3. 算两个数：一致率（和你判的相同的比例）、误放率（你判不过、模型判通过的比例）。一致率 < 90% 或误放率 > 5%，改 `graders.py` 里 `judge_with_llm` 的提示词，再来一次。
4. 回到 Lab 03 B 的诊断 Agent，在系统提示里加一条规则（比如“订单为 0 时相关字段写待确认”），发布新版本。
5. 先跑一次门禁：

```bash
python run_eval.py --base ... --api-key ... --app diagnose --trials 1 --gate
```

看输出里“与基线相比新坏的用例”。如果通过率不低于基线，这次修改可以合并。

### 看什么

- 判分器和你不一致的那几条，是谁错了？如果是你，说明判分标准没写清楚。
- 改一条规则，有没有别的用例从过变成不过？

## 自检

- [ ] A 部分：`test-graders.py` 输出 ALL OK；8 条触达用例的判定表填完
- [ ] A 部分：能说出哪几条是代码判、哪几条要人看、为什么
- [ ] B 部分：9 次运行完成，pass^3 表填完，成本时延最大值记了
- [ ] B 部分：至少一条失败用例的归因表，证据来自轨迹
- [ ] B 部分：两份样例轨迹的检查结果符合预期
- [ ] （选做）C 部分：校准记录（一致率、误放率）；一次门禁运行

<Check id="s04:lab" label="Lab 04 · 完成 A、B 两部分（C 选做）" />

<Faq items='[
  {"q":"批量运行在哪里？找不到这个入口。","a":"在 Workflow 的运行面板（右上角「运行」旁边的下拉菜单）里，不同版本位置略有差异。找不到就用 API：给 run_eval.py 传 --app touch，它会对每个 member_id 调一次工作流接口，效果相同。"},
  {"q":"跑一次要多久、多少钱？","a":"诊断 Agent 单次 30–90 秒、0.1–0.3 元，9 次大约 5–10 分钟、1–3 元。触达工作流单次几秒、几厘钱。"},
  {"q":"Dify 返回的轨迹格式和脚本里的不一样？","a":"Agent 节点内部工具调用的格式随版本变过。to_trajectory 做了宽松匹配，匹配不到就手动整理成 sample_traj_good.json 的格式，判分逻辑不变。"}
]' />
