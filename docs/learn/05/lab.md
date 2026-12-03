---
title: Lab 05 · 容器化 + 调度服务 + 回调 mock
---

<p class="lead">把 Lab 03 的工具服务打成镜像，写一个带灰度、重试、日志的调度服务，用一个 mock 代替企微回调。三部分：A 必做，B 必做，C 选做。做完你手里就有一条“容器 → 调用 → 日志 → 报表”的最小上线链路。</p>

<div class="meta-row">
  <span>⏱ 预计 A 40 分钟 · B 60 分钟 · C 40 分钟</span>
  <span>前置 七张知识卡 · Lab 03、04 完成 · Docker 可用</span>
  <span>工具 Docker / Compose · FastAPI · requests</span>
  <span>费用 预计 1–3 元</span>
</div>

文件在 `public/data/lab05/`（[数据包](/data/lab05-data.zip)）：

| 文件 | 用途 |
|---|---|
| `Dockerfile` / `docker-compose.yml` | 工具服务镜像与编排 |
| `.env.example` | 配置模板，复制为 `.env` |
| `touch_scheduler.py` | 调度服务：灰度、重试、JSON 日志、告警 |
| `make_report.py` | 从日志出三张表 |
| `wecom_mock.py` | 企微审批回调的 mock |
| `Dockerfile.langgraph` / `langgraph_api.py` | 选做：把 LangGraph Agent 包成服务 |

## A 部分：工具服务容器化（必做）

### 步骤

1. 确认 `docker --version` 和 `docker compose version` 能执行。
2. 在 `public/data/lab05/` 目录下：

```bash
docker compose up -d --build lab-tools
docker compose ps        # 状态应该是 healthy，约 30 秒后
curl http://127.0.0.1:8000/docs
```

3. 打开 Dockerfile，对照知识卡 03 认一遍：基础镜像、依赖、复制了什么、健康检查怎么写。
4. 把 Dify 里 Lab 03 的五个工具地址改成 `http://host.docker.internal:8000/openapi.json`（Dify 也在本机 Docker 时），重新导入，跑一次 Lab 03 B 确认能调通。
5. 做一次知识卡 02 说的错误实验：把容器停掉（`docker compose stop lab-tools`），在 Dify 里跑一次诊断，看 Agent 收到什么错误、它有没有反复重试。再启动。

### 看什么

- 容器里的服务读的是镜像内的 csv。线上应该改成挂载只读卷或连数据库，想一下差别在哪。
- 工具服务挂了，Dify 的 Agent 是停下报告，还是一直试？这决定知识卡 02 里 `retryable` 要怎么传。

## B 部分：调度服务（必做）

### 步骤

1. 复制 `.env.example` 为 `.env`，填 Dify 地址和触达应用的 Key（Lab 03 A 的工作流，发布后在「访问 API」里生成）。
2. 先不调 Dify，演练一次：

```bash
python touch_scheduler.py --dry-run --csv ../user_360.csv
python touch_scheduler.py --percent 30 --dry-run --force --csv ../user_360.csv
```

记录 5% 和 30% 各纳入多少人，和知识卡 06 的表对比。
3. 调真实 Dify（触达工作流每天跑一次）：

```bash
python touch_scheduler.py
python touch_scheduler.py            # 第二次应该提示“今天已经跑过”
```

4. 打开 `logs/runs-当月.jsonl`，找到那一行，对照知识卡 04 的字段表：标识、过程、结果、成本四组各有哪些字段、缺哪些。
5. 出报表：

```bash
python make_report.py
```

6. 故意制造一次失败：把 `.env` 里的 Key 改错，`--force` 再跑一次，看日志里的 `error`、`retryable`，以及 `ALERT` 那一行。改回正确 Key。
7. 把调度服务放进容器跑一次（可选）：

```bash
docker compose run --rm scheduler --dry-run
```

### 看什么

- 幂等是怎么实现的（看 `already_ran_today`）；为什么重试 3 次只针对可重试的错误。
- 成本告警的算法（日均成本 > 预算 130%）合理吗？月初那几天会不会误报？想一想怎么改。

## C 部分：审批回调 mock 与故障演练（选做）

### 步骤

1. 启动 mock：`docker compose up -d --build wecom-mock`，或本地 `python wecom_mock.py`。
2. 模拟小林审批 10 条：approved 6 条、edited 2 条、rejected 2 条（rejected 带 reason），用 curl 逐条 POST 到 `/approval`，请求体形如 `{"member_hash": "9f2e", "verdict": "rejected", "reason": "券太多"}`。
3. 查通过率：`curl http://127.0.0.1:8090/approval/rate`。看 `direct_send_rate` 和 `reject_reasons`，对应 04 段卡 08 的免费标签。
4. 演练回滚：在 Dify 里把触达工作流切回上一个发布版本，计时；`docker compose stop lab-tools`，再计时。把两个时间写进知识卡 06 的回滚演练记录。
5. （选做）LangGraph Agent 也打成服务：

```bash
docker build -t lab-langgraph -f lab05/Dockerfile.langgraph .
docker run --rm -p 8010:8010 --env-file lab05/.env lab-langgraph
curl -X POST http://127.0.0.1:8010/diagnose -H "Content-Type: application/json" -d '{"member_id":"M0042"}'
```

对照基础轨的部署矩阵：这就是“代码框架自己跑”那条路的最小形态。

## 自检

- [ ] A 部分：`lab-tools` 状态 healthy；Dify 通过容器地址调通五个工具
- [ ] A 部分：工具服务停掉时 Agent 的行为已记录
- [ ] B 部分：两次 dry-run 的人数记录；真实运行一次；幂等生效
- [ ] B 部分：日志字段对照表填完；三张表能生成
- [ ] B 部分：Key 错误时的日志和 ALERT 行已记录
- [ ] （选做）C 部分：mock 通过率接口返回正确；回滚演练两个时间记录
- [ ] （选做）LangGraph Agent 镜像能启动并响应一次请求

<Check id="s05:lab" label="Lab 05 · 完成 A、B 两部分（C 选做）" />

<Faq items='[
  {"q":"本机 Docker Desktop 和 Dify 都在跑，工具地址到底填哪个？","a":"Dify 在 Docker 里，工具服务也在 Docker 里，两者在同一个 compose 网络就用服务名 http://lab-tools:8000；不在同一个网络，用 http://host.docker.internal:8000，它指向宿主机上映射的 8000 端口。都不行再检查防火墙。"},
  {"q":"Dify 阻塞模式跑几十个人要几分钟，不会超时吗？","a":"调度服务把超时设到 600 秒，够用。再长就应该改成异步：先提交，再每 10 秒查一次状态，这是知识卡 02 的第二种方式，可以当练习。"},
  {"q":"没有真实企微，mock 有意义吗？","a":"有。它验证的是“审批结果怎么回到系统、怎么算通过率”这条链路，和企微无关。接真实企微时只换回调地址和鉴权，其余不变。"}
]' />
