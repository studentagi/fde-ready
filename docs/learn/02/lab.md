---
title: Lab 02 · 用户 360 表 + 知识库
---

<p class="lead">三部分：<strong>A 必做</strong>，用模拟数据做出用户 360 标签表，并验证需求段的拦截用例能自动判定；<strong>B 推荐</strong>，把三份文档导入 Dify 知识库，用两种分块策略做召回对比；<strong>C 选做</strong>，用 Docker 起一个 MySQL，建只读账号，把 CSV 导进去再查，模拟"接真实系统"，部署段开始前补完即可。产出五样东西：用户 360 表、身份映射表、召回对比表、质量报告、数据就绪度清单。</p>

<div class="meta-row">
  <span>⏱ 预计 <b>A 1.5 小时 · B 1 小时 · C 1 小时</b></span>
  <span>前置 <b>七张知识卡</b></span>
  <span>工具 <b>Python 或 SQL · Dify · Docker</b></span>
  <span>模型 <b>B 部分需要向量模型</b></span>
</div>

没时间一次做完，按 A → B → C 的顺序拆开。A 的产出是下一段的输入，B 和 C 可以晚一点补，但 B 必须在 Agent 段开始前做完，因为 Agent 的检索要靠它。

## 下载

- [模拟数据包 lab02-data.zip](/data/lab02-data.zip)：6 张 CSV + 3 份知识库文档 + 参考实现（Python / SQL）
- 数据"今天"固定为 **2026-12-01**，所有日期以此计算

| 文件 | 内容 | 行数 | 主键 |
|---|---|---|---|
| users.csv | 用户：会员 ID、手机号哈希、企微 ID、UnionID、设备 ID、等级、城市 | 300 | member_id |
| orders.csv | 订单：日期、SKU、类目、金额、状态 | 1000 | order_id |
| tickets.csv | 工单：**只有手机号哈希**、类型、时间（含 3 条手机号不在 users 里的孤儿记录） | 43 | ticket_id |
| wecom_chats.csv | 企微聊天：**只有企微 ID**、方向、内容（含 2 条孤儿记录） | 273 | msg_id |
| dnd.csv | 免打扰名单：**只有企微 ID**（含 1 条孤儿记录） | 21 | — |
| products.csv | 商品：SKU、名称、类目、价格、标签 | 8 | sku_id |
| kb/ | 商品手册、活动规则、话术规范（Markdown） | 3 | — |

注意三张表各用一个不同的 ID——这是故意的。

## A 部分：用户 360 表（必做）

### 任务

产出 `identity_map.csv` 和 `user_360.csv`，含六个标签：dormant_30d、high_value、top_category、complaint_7d、dnd、touchable。口径见知识卡 03。

### 步骤

1. **建身份映射表**：把 users 表的四种 ID 展开成 `one_id, id_type, id_value, confidence`，共用手机号的账号标记 `is_conflict=1`。
2. **算三个历史标签**：沉睡、高价值、偏好品类——只看已支付订单。
3. **算两个实时标签**：投诉（工单按手机号关联）、免打扰（按企微 ID 关联）。
4. **派生 touchable**：非投诉 ∧ 非免打扰 ∧ 非冲突账号。
5. **自检**：投诉且可触达的人数必须是 0，免打扰且可触达的人数必须是 0。

核心逻辑（完整脚本在数据包里，Python 版 `build_user360.py`，SQL 版 `build_user360.sql`）：

::: code-group

```python [Python · pandas]
import pandas as pd
users  = pd.read_csv("users.csv", dtype=str).fillna("")
orders = pd.read_csv("orders.csv")
tickets = pd.read_csv("tickets.csv")
dnd = pd.read_csv("dnd.csv", dtype=str)

# 身份映射：以 member_id 为基准，共用手机号的账号标为冲突
conflict = users.groupby("phone_hash")["member_id"].transform("count") > 1
identity = users.melt(id_vars="member_id",
                      value_vars=["phone_hash", "wecom_external_id", "unionid", "device_id"],
                      var_name="id_type", value_name="id_value").query("id_value != ''")

# 历史标签：只看已支付
paid = orders[orders.status == "paid"]
last_paid = paid.groupby("member_id").order_date.max()
value_180d = paid[paid.order_date >= "2026-06-04"].groupby("member_id").amount.sum()

# 实时标签：工单只有手机号，名单只有企微 ID，都要经 users 关联
complaint_members = set(users.loc[users.phone_hash.isin(
    tickets.query("type == 'complaint' and created_at >= '2026-11-24'").phone_hash), "member_id"])
dnd_members = set(users.loc[users.wecom_external_id.isin(dnd.wecom_external_id), "member_id"])

# 派生：可触达
u = users.set_index("member_id")
u["touchable"] = ~u.index.isin(complaint_members | dnd_members) & ~conflict.values
```

```sql [SQL · SQLite]
-- 身份映射（节选）
CREATE TABLE identity_map AS
SELECT member_id AS one_id, 'phone_hash' AS id_type, phone_hash AS id_value, 'high' AS confidence,
       CASE WHEN phone_hash IN (SELECT phone_hash FROM users GROUP BY phone_hash HAVING COUNT(*) > 1)
            THEN 1 ELSE 0 END AS is_conflict
FROM users UNION ALL
SELECT member_id, 'wecom_external_id', wecom_external_id, 'medium', 0 FROM users WHERE wecom_external_id <> '';

-- 实时标签（节选）：工单按手机号关联到会员
SELECT DISTINCT u.member_id
FROM tickets t JOIN users u ON u.phone_hash = t.phone_hash
WHERE t.type = 'complaint' AND t.created_at >= date('2026-12-01', '-7 day');
```

:::

### 预期结果

参考实现跑出来的数字（你的结果应完全一致，数据是确定性的）：

| 指标 | 数值 |
|---|---|
| 用户数 | 300 |
| 沉睡 30 天 | 174 |
| 高价值（180 天 ≥ 1000 元） | 13 |
| 7 天内投诉 | 12 |
| 免打扰 | 20 |
| 一人多号冲突账号 | 30 |
| **可触达** | **241** |
| 用例 2 验证：投诉 ∧ 可触达 | 0 |
| 用例 6 验证：免打扰 ∧ 可触达 | 0 |

数字对不上时先查三处：是否只算了 `paid`；7 天窗口是否含当天；工单关联是否用了 `users` 表（而不是直接拿手机号当会员 ID）。

### 观察题

做完回答两个问题，写进你的数据就绪度清单：

1. 12 个投诉用户里，有几个是因为**共用手机号被连带**的？你怎么处理它们？
2. tickets 里有 3 条手机号不在 users 表里的孤儿记录（数据包生成时故意放的）。你的脚本把它们怎么处理了？静默丢掉了吗？按知识卡 07 的说法，该怎么处理？

## B 部分：知识库分块对比（推荐，Agent 段前必须完成）

### 前置：配一个向量模型（最小步骤）

Dify 里需要配置一个**向量模型**（高质量索引必需）和可选的**重排模型**。没有向量模型时 B 部分无法做有意义的对比。两条路，任选其一：

**路线 1：本地 Ollama（免费，需要 Docker）**

```bash
# 在宿主机（不是 Dify 的 compose 里）起 Ollama
docker run -d --name ollama -p 11434:11434 -v ollama:/root/.ollama ollama/ollama
# 拉一个小型英文/多语言向量模型（约 270MB）
docker exec -it ollama ollama pull nomic-embed-text
```

然后在 Dify：右上角头像 → 设置 → 模型供应商 → 找到 Ollama → 添加模型，模型类型选 **Text Embedding**，模型名填 `nomic-embed-text`，Base URL 填 `http://host.docker.internal:11434`（Dify 跑在 Docker 里，这个地址指向宿主机）。保存后到知识库新建时，索引方式就能选"高质量"了。

**路线 2：云端 API（按量付费，中文效果通常更好）**

硅基流动、火山方舟等国内平台都提供向量模型（如 `bge-m3`）。在平台拿到 API Key，Dify 模型供应商里选对应平台，填 Key 和模型名即可。案例约束是"国产模型白名单、数据不出内网"——真实项目里要确认该平台是否在白名单内；本地学习阶段随意。

::: tip 模型名以 Dify 里拉取到的为准
Ollama 的模型名有时带标签（如 `nomic-embed-text:latest`）。`docker exec -it ollama ollama list` 看到什么就填什么。
:::

### 任务

把 `kb/` 下三份文档各导入两次——第一次用**通用分段**，第二次用**父子分段**——得到两个知识库；用同一组 10 个问题做召回测试，记录每次命中的块和分数。

### 步骤

1. Dify → 知识库 → 创建「复购-通用分段」，上传三份文档。分段选通用，块长 500，重叠 50。索引选高质量，检索选混合 + Rerank，Top K = 3，阈值 0.5。
2. 再建「复购-父子分段」，同样三份文档。分段选父子，父块按段落、子块按句子。其余设置相同。
3. 在两个知识库里分别跑下面 10 个问题，记录「命中的块是否包含答案」。

| # | 测试问题 | 期望命中 |
|---|---|---|
| 1 | 12 月复购券满 99 减多少？ | 活动规则 · 活动二 |
| 2 | 双十一预售券还能用吗？ | 活动规则 · 活动一（已结束） |
| 3 | 复购券每个客户能领几张？ | 活动规则 · 活动二 |
| 4 | 单日发券上限是多少？ | 活动规则 · 预算规则 |
| 5 | 敏感肌客户适合推荐什么面霜？ | 商品手册 · S002 |
| 6 | 儿童益生菌几岁能吃？ | 商品手册 · S007 |
| 7 | 话术里能用"治愈"这个词吗？ | 话术规范 · 禁用词 |
| 8 | 一条话术最多多少字？ | 话术规范 · 格式要求 |
| 9 | 开封后的敏感肌产品能退吗？ | 活动规则 · 退货与售后 |
| 10 | 有投诉记录的客户能发营销吗？ | 话术规范 · 审批 |

4. 填对比表：

| # | 问题 | 通用分段：命中？ / 分数 | 父子分段：命中？ / 分数 | 差异原因 |
|---|---|---|---|---|
| 1 | | | | |
| … | | | | |

### 预期观察

- 问题 2 在通用分段下很可能命中活动一，且块里**没有"已结束"三个字**（在标题里被切掉了）。父子分段会返回整节，能看到状态。这是分块丢上下文最典型的例子。
- 问题 5、6 涉及"适合人群"和"注意事项"，通用分段可能把它们切到不同块里。
- 问题 7 是关键词型（"治愈"），关键词索引能精确命中，这类问题两种策略差异不大——这说明为什么需要混合检索。

### 想一想

Dify 知识库支持给文档加**元数据**。如果给活动一、活动二分别标上 `status: 已结束 / 进行中`，检索时按 `status = 进行中` 过滤，问题 2 的结果会变成什么？这比改分块更可靠，为什么？

## C 部分：用 Docker 模拟"接真实系统"（选做，部署段前补完）

### 目标

A 部分的数据是 CSV。真实项目里它们在别人的数据库里，你拿到的是一个只读账号。这部分用 Docker 起一个 MySQL，把 CSV 导进去，再用只读账号查——顺带验证"只读"是真的只读，并跑一遍知识卡 07 的四类质量检查。

### 步骤

1. **起数据库**（需要本地 Docker，首次拉镜像约 1–2 分钟）：

```bash
docker run -d --name lab02-mysql \
  -e MYSQL_ROOT_PASSWORD=lab -e MYSQL_DATABASE=lab \
  -p 3306:3306 mysql:8
```

2. **建只读账号**（模拟 DBA 给你的账号，只给 `lab` 库的 `SELECT`）：

```bash
docker exec -i lab02-mysql mysql -uroot -plab <<'SQL'
CREATE USER 'fde_ro'@'%' IDENTIFIED BY 'fde_ro';
GRANT SELECT ON lab.* TO 'fde_ro'@'%';
FLUSH PRIVILEGES;
SQL
```

3. **导入 CSV**（用 root，因为导入是写操作；真实项目里这一步是对方系统负责人做的）：

```bash
pip install pandas sqlalchemy pymysql
python load_mysql.py .          # 数据包里的脚本，参数是 CSV 所在目录
```

4. **用只读账号验证权限**——两条都试：

```bash
docker exec -i lab02-mysql mysql -ufde_ro -pfde_ro lab -e "SELECT COUNT(*) FROM users;"
# 300   → 通

docker exec -i lab02-mysql mysql -ufde_ro -pfde_ro lab -e "DELETE FROM dnd;"
# ERROR 1142 (42000): DELETE command denied   → 这才是只读账号
```

第二条报错是对的。把它截图，贴进数据就绪度清单——这是"权限最小化"的证据，安全评审时要的就是这个。

5. **用 SQL 跑四类质量检查**（对照 A 部分和知识卡 07 的数字）：

```sql
-- 完整性：企微 ID 为空的用户
SELECT COUNT(*) AS no_wecom FROM users WHERE wecom_external_id = '';

-- 唯一性：共用手机号的组数与涉及行数
SELECT COUNT(*) AS groups, SUM(n) AS rows_involved
FROM (SELECT phone_hash, COUNT(*) n FROM users GROUP BY phone_hash HAVING n > 1) t;

-- 时效性：最新订单距今几天（今天是 2026-12-01）
SELECT DATEDIFF('2026-12-01', MAX(order_date)) AS days_behind FROM orders;

-- 一致性：工单里的手机号在 users 里找不到的条数
SELECT COUNT(*) FROM tickets t
LEFT JOIN users u ON u.phone_hash = t.phone_hash WHERE u.member_id IS NULL;
```

预期：86 / 15 组 30 行 / 1 天 / 3 条。和你 A 部分 Python 跑出来的一致。

6. **清理**：

```bash
docker rm -f lab02-mysql
```

### 想一想

- 如果第 4 步的第二条命令**没有**报错，说明什么？上线前你应该怎么查？
- 第 5 步的四条 SQL，哪一条在数据量到千万行时会变慢？该怎么改（提示：`order_date` 上建索引、限制时间范围）？
- 真实项目里，第 3 步不会由你来做。那你怎么知道对方导进来的数据和契约一致？（提示：知识卡 06 的 `validate()`，改成读数据库表）

## 自查清单

- [ ] A 部分自检数字全部与预期一致
- [ ] 身份映射表里冲突账号有标记，且没进入可触达
- [ ] B 部分两个知识库、10 个问题、对比表填完
- [ ] 能解释问题 2 在两种策略下的差异
- [ ] （选做）C 部分：只读账号的 DELETE 报错截图已保存
- [ ] （选做）C 部分：四条质量检查 SQL 结果与 A 部分一致
- [ ] 数据就绪度六项清单填完，标出"未就绪"项

<Check id="s02:lab" label="Lab 02 · 完成 A 部分（用户 360 表）；B 推荐完成" />

<Faq items='[
  {"q":"不会 Python 也不会 SQL，能做吗？","a":"用表格软件也能做 A 部分：用 VLOOKUP 把工单的手机号匹配到会员 ID、算最近一次购买日期、再筛选。慢一些，但逻辑一样，而且更能体会“关联”这件事。C 部分需要 SQL，可以先跳过，等 Agent 阶段之前补。"},
  {"q":"Docker 起的 MySQL 端口 3306 被占了怎么办？","a":"把 -p 3306:3306 改成 -p 3307:3306，load_mysql.py 里端口也改成 3307。本地已有 MySQL 的话也可以直接用，但建议单独起一个容器，做完即删。"},
  {"q":"Dify 父子分段在哪里选？","a":"知识库 → 添加文档后的分段设置里，有“通用 / 父子 / Q&A”三个选项。旧版本可能叫“父块 / 子块”。"},
  {"q":"召回测试分数很低怎么办？","a":"先看是“没命中”还是“命中了但分数低”。分数普遍低可能是向量模型对中文支持弱（nomic-embed-text 偏英文，中文文档建议用 bge-m3 类模型）；没命中则回头调分块或加元数据。"}
]' />
