# FDE.ready

面向 FDE（Forward Deployed Engineer，驻场交付工程师）的公开学习站。用一条完整的案例走完从进场到撤离的六段链路：

```
进场 00 → 需求 01 → 数据 02 → Agent 03 → 评测 04 → 部署 05 → 复用与移交 06
```

贯穿案例是「私域复购运营 Agent」：一家中型消费品电商的运营小林，每天决定对哪些会员触达、说什么。每一段都有知识卡、动手 Lab、常见坑、验收清单和延伸资源。

## 本地运行

```bash
npm install
npm run dev        # http://localhost:5173
npm run build      # 产物在 docs/.vitepress/dist
```

Lab 的 Python 脚本在 `docs/public/data/lab0X/`，依赖按各段 Lab 页说明安装。

## 目录

| 路径 | 内容 |
|---|---|
| `docs/learn/00..06` | 七段课程正文 |
| `docs/learn/case-file.md` | 案例档案：随章节生长的项目全貌 |
| `docs/foundations/` | 基础轨：数据底座、数仓分层、MCP、Agent 框架、Harness |
| `docs/public/data/` | 模拟数据集、知识库、各段 Lab 脚本与数据包 |
| `scripts/` | 数据生成与自检脚本 |

## 状态

00–06 七段全部可学习；基础轨部分页面仍在编写中。更新记录见站内「关于」页。
