// 开发用：统计模拟数据的质量检查结果，供 02 段「数据质量」知识卡引用
import { DatabaseSync } from 'node:sqlite'
import { readFileSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const data = join(root, 'docs', 'public', 'data')
const db = new DatabaseSync(':memory:')
function loadCsv(name) {
  const lines = readFileSync(join(data, name + '.csv'), 'utf8').trim().split('\n')
  const header = lines[0].split(',')
  db.exec(`CREATE TABLE ${name} (${header.map((c) => `${c} TEXT`).join(',')})`)
  const parse = (l) => { const out = []; let cur = '', q = false; for (const ch of l) { if (ch === '"') q = !q; else if (ch === ',' && !q) { out.push(cur); cur = '' } else cur += ch } out.push(cur); return out }
  const ins = db.prepare(`INSERT INTO ${name} VALUES (${header.map(() => '?').join(',')})`)
  for (const l of lines.slice(1)) ins.run(...parse(l))
}
for (const t of ['users', 'orders', 'tickets', 'dnd', 'wecom_chats']) loadCsv(t)

const q = (sql) => db.prepare(sql).all()
console.log('users 空值:', q(`SELECT SUM(wecom_external_id='') AS no_wecom, SUM(unionid='') AS no_unionid, SUM(device_id='') AS no_device, COUNT(*) AS n FROM users`))
console.log('共用手机号组数 / 账号数:', q(`SELECT COUNT(*) AS groups FROM (SELECT phone_hash FROM users GROUP BY phone_hash HAVING COUNT(*)>1)`), q(`SELECT COUNT(*) AS accounts FROM users WHERE phone_hash IN (SELECT phone_hash FROM users GROUP BY phone_hash HAVING COUNT(*)>1)`))
console.log('orders 引用不存在会员:', q(`SELECT COUNT(*) AS n FROM orders WHERE member_id NOT IN (SELECT member_id FROM users)`))
console.log('orders 最新日期 / 最旧日期:', q(`SELECT MAX(order_date) AS latest, MIN(order_date) AS oldest FROM orders`))
console.log('orders 金额<=0 或状态异常:', q(`SELECT SUM(CAST(amount AS REAL)<=0) AS bad_amount, SUM(status NOT IN ('paid','refunded','cancelled')) AS bad_status FROM orders`))
console.log('tickets 手机号不在 users:', q(`SELECT COUNT(*) AS n FROM tickets WHERE phone_hash NOT IN (SELECT phone_hash FROM users)`))
console.log('dnd 企微ID不在 users:', q(`SELECT COUNT(*) AS n FROM dnd WHERE wecom_external_id NOT IN (SELECT wecom_external_id FROM users)`))
console.log('wecom_chats 企微ID不在 users:', q(`SELECT COUNT(*) AS n FROM wecom_chats WHERE wecom_external_id NOT IN (SELECT wecom_external_id FROM users)`))
console.log('一张手机号对应多个会员的组:', q(`SELECT phone_hash, GROUP_CONCAT(member_id) AS ids FROM users GROUP BY phone_hash HAVING COUNT(*)>1 LIMIT 3`))
console.log('同名标签冲突示例：同一 member 在 users 里出现次数>1:', q(`SELECT COUNT(*) AS n FROM (SELECT member_id FROM users GROUP BY member_id HAVING COUNT(*)>1)`))
