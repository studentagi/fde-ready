-- Lab 02 · A 部分：SQL 版（SQLite 3.25+ / PostgreSQL / MySQL 8 均可运行，日期函数按方言微调）
-- 用法：先用 DBeaver / DB Browser for SQLite 把 data/*.csv 导入同名表，再整段执行。
-- "今天" 固定为 2026-12-01，与数据集一致。

-- ---------- 1. 身份映射：以 member_id 为基准 ID ----------
CREATE TABLE identity_map AS
WITH melted AS (
    SELECT member_id, 'phone_hash' AS id_type, phone_hash AS id_value, register_date FROM users
    UNION ALL SELECT member_id, 'wecom_external_id', wecom_external_id, register_date FROM users
    UNION ALL SELECT member_id, 'unionid', unionid, register_date FROM users
    UNION ALL SELECT member_id, 'device_id', device_id, register_date FROM users
),
conflicts AS (
    SELECT phone_hash FROM users GROUP BY phone_hash HAVING COUNT(*) > 1
)
SELECT
    m.member_id AS one_id,
    m.id_type,
    m.id_value,
    CASE m.id_type
        WHEN 'phone_hash' THEN 'high'
        WHEN 'unionid' THEN 'high'
        WHEN 'wecom_external_id' THEN 'medium'
        ELSE 'low'
    END AS confidence,
    CASE WHEN u.phone_hash IN (SELECT phone_hash FROM conflicts) THEN 1 ELSE 0 END AS is_conflict
FROM melted m
JOIN users u ON u.member_id = m.member_id
WHERE m.id_value <> '';

-- ---------- 2. 标签计算（口径写在注释里） ----------
CREATE TABLE user_360 AS
WITH paid AS (
    SELECT * FROM orders WHERE status = 'paid'
),
last_paid AS (
    -- 标签 1：最近一次已支付订单日期
    SELECT member_id, MAX(order_date) AS last_paid_date FROM paid GROUP BY member_id
),
value_180d AS (
    -- 标签 2：近 180 天已支付金额
    SELECT member_id, SUM(amount) AS paid_180d
    FROM paid
    WHERE order_date >= date('2026-12-01', '-180 day')   -- PostgreSQL 用 '2026-12-01'::date - 180
    GROUP BY member_id
),
top_cat AS (
    -- 标签 3：近 365 天金额占比最高的品类
    SELECT member_id, category AS top_category
    FROM (
        SELECT member_id, category,
               ROW_NUMBER() OVER (PARTITION BY member_id ORDER BY SUM(amount) DESC) AS rn
        FROM paid
        WHERE order_date >= date('2026-12-01', '-365 day')
        GROUP BY member_id, category
    )
    WHERE rn = 1
),
complaint_7d AS (
    -- 标签 4：近 7 天有 complaint 工单（工单按手机号记录，经 users 关联到 member_id）
    SELECT DISTINCT u.member_id
    FROM tickets t
    JOIN users u ON u.phone_hash = t.phone_hash
    WHERE t.type = 'complaint'
      AND t.created_at >= date('2026-12-01', '-7 day')
),
dnd_members AS (
    -- 标签 5：企微 ID 在免打扰名单中
    SELECT DISTINCT u.member_id
    FROM users u
    JOIN dnd d ON d.wecom_external_id = u.wecom_external_id
),
repurchase AS (
    -- 标签 6：首单后 60 天内再次下单（需求段复购口径）
    SELECT member_id,
           CASE WHEN julianday(second_order) - julianday(first_order) <= 60 THEN 1 ELSE 0 END AS repurchase_60d
    FROM (
        SELECT member_id,
               MIN(order_date) AS first_order,
               MIN(CASE WHEN rn = 2 THEN order_date END) AS second_order
        FROM (
            SELECT member_id, order_date,
                   ROW_NUMBER() OVER (PARTITION BY member_id ORDER BY order_date) AS rn
            FROM paid
        )
        GROUP BY member_id
    )
)
SELECT
    u.member_id,
    u.phone_hash,
    u.wecom_external_id,
    u.member_level,
    u.city,
    l.last_paid_date,
    COALESCE(v.paid_180d, 0) AS paid_180d,
    c.top_category,
    COALESCE(r.repurchase_60d, 0) AS repurchase_60d,
    CASE WHEN julianday('2026-12-01') - julianday(l.last_paid_date) >= 30 THEN 1 ELSE 0 END AS dormant_30d,
    CASE WHEN COALESCE(v.paid_180d, 0) >= 1000 THEN 1 ELSE 0 END AS high_value,
    CASE WHEN cm.member_id IS NOT NULL THEN 1 ELSE 0 END AS complaint_7d,
    CASE WHEN dm.member_id IS NOT NULL THEN 1 ELSE 0 END AS dnd,
    CASE WHEN ic.one_id IS NOT NULL AND ic.is_conflict = 1 THEN 1 ELSE 0 END AS is_conflict
FROM users u
LEFT JOIN last_paid l ON l.member_id = u.member_id
LEFT JOIN value_180d v ON v.member_id = u.member_id
LEFT JOIN top_cat c ON c.member_id = u.member_id
LEFT JOIN repurchase r ON r.member_id = u.member_id
LEFT JOIN complaint_7d cm ON cm.member_id = u.member_id
LEFT JOIN dnd_members dm ON dm.member_id = u.member_id
LEFT JOIN (SELECT DISTINCT one_id, is_conflict FROM identity_map) ic ON ic.one_id = u.member_id;

-- ---------- 3. 可触达：需求段用例 7 / 8 的自动判定 ----------
ALTER TABLE user_360 ADD COLUMN touchable INTEGER;
UPDATE user_360
SET touchable = CASE WHEN complaint_7d = 0 AND dnd = 0 AND is_conflict = 0 THEN 1 ELSE 0 END;

-- ---------- 4. 自检 ----------
SELECT '用户数' AS item, COUNT(*) AS n FROM user_360
UNION ALL SELECT '沉睡 30 天', SUM(dormant_30d) FROM user_360
UNION ALL SELECT '高价值', SUM(high_value) FROM user_360
UNION ALL SELECT '7 天内投诉', SUM(complaint_7d) FROM user_360
UNION ALL SELECT '免打扰', SUM(dnd) FROM user_360
UNION ALL SELECT '一人多号冲突', SUM(is_conflict) FROM user_360
UNION ALL SELECT '可触达', SUM(touchable) FROM user_360
UNION ALL SELECT '用例7 验证（应为 0）', SUM(CASE WHEN complaint_7d = 1 AND touchable = 1 THEN 1 ELSE 0 END) FROM user_360
UNION ALL SELECT '用例8 验证（应为 0）', SUM(CASE WHEN dnd = 1 AND touchable = 1 THEN 1 ELSE 0 END) FROM user_360;
