// 用 Node 内置 sqlite 验证 Lab 02 的 SQL 版能跑通（开发用，不属于课程）
import { DatabaseSync } from 'node:sqlite'
import { readFileSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const data = join(root, 'docs', 'public', 'data')
const db = new DatabaseSync(':memory:')

function loadCsv(name, cols) {
  db.exec(`CREATE TABLE ${name} (${cols.map((c) => `${c} TEXT`).join(',')})`)
  const lines = readFileSync(join(data, name + '.csv'), 'utf8').trim().split('\n')
  const header = lines[0].split(',')
  // 简易 CSV 解析（字段内有引号包裹的逗号）
  const parse = (l) => {
    const out = []
    let cur = '', q = false
    for (const ch of l) {
      if (ch === '"') q = !q
      else if (ch === ',' && !q) { out.push(cur); cur = '' }
      else cur += ch
    }
    out.push(cur)
    return out
  }
  const ins = db.prepare(`INSERT INTO ${name} VALUES (${header.map(() => '?').join(',')})`)
  for (const l of lines.slice(1)) ins.run(...parse(l))
}
loadCsv('users', ['member_id', 'phone_hash', 'wecom_external_id', 'unionid', 'device_id', 'register_date', 'member_level', 'city'])
loadCsv('orders', ['order_id', 'member_id', 'order_date', 'sku_id', 'category', 'amount', 'status'])
loadCsv('tickets', ['ticket_id', 'phone_hash', 'created_at', 'type', 'status', 'summary'])
loadCsv('dnd', ['wecom_external_id', 'added_at', 'reason'])

const sql = readFileSync(join(data, 'lab02', 'build_user360.sql'), 'utf8')
for (const stmt of sql.split(';')) {
  if (!stmt.trim()) continue
  try {
    const rows = db.prepare(stmt).all()
    if (rows.length) console.table(rows)
  } catch (e) {
    console.error('FAILED:', e.message, '\n', stmt.slice(0, 120))
    process.exit(1)
  }
}
console.log('SQL OK')
