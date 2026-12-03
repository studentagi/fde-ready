// 生成 02 段 Lab 用的模拟数据（确定性随机，"今天" 固定为 2026-12-01）
// 运行：node scripts/gen-mock-data.mjs
import { mkdirSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const out = join(root, 'docs', 'public', 'data')
mkdirSync(out, { recursive: true })

// 确定性随机
function mulberry32(seed) {
  return function () {
    let t = (seed += 0x6d2b79f5)
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}
const rand = mulberry32(20261201)
const pick = (arr) => arr[Math.floor(rand() * arr.length)]
const chance = (p) => rand() < p
const hex = (n) => Math.floor(rand() * 16 ** n).toString(16).padStart(n, '0')

const TODAY = new Date('2026-12-01T00:00:00+08:00')
const daysAgo = (n) => {
  const d = new Date(TODAY)
  d.setDate(d.getDate() - n)
  return d.toISOString().slice(0, 10)
}
const pad = (n) => String(n).padStart(4, '0')

// ---------- 商品 ----------
const products = [
  ['S001', '燕麦舒缓洁面乳', '敏感肌护理', 89, '敏感肌,无酒精,氨基酸'],
  ['S002', '神经酰胺保湿霜', '敏感肌护理', 159, '敏感肌,修护屏障,秋冬'],
  ['S003', '积雪草舒缓面膜 10 片', '敏感肌护理', 119, '敏感肌,晒后,补水'],
  ['S004', '酵素洗衣液 2kg', '家居清洁', 69, '母婴可用,低泡,持久留香'],
  ['S005', '厨房重油污清洁剂', '家居清洁', 39, '强力去油,柠檬香'],
  ['S006', '婴儿保湿润肤露', '母婴用品', 99, '婴儿,无香精,全身可用'],
  ['S007', '儿童益生菌 30 袋', '母婴用品', 139, '儿童,肠道健康,3 岁以上'],
  ['S008', '每日坚果 30 包', '零食保健', 129, '成人,低盐,办公零食'],
]
writeFileSync(
  join(out, 'products.csv'),
  'sku_id,sku_name,category,price,tags\n' +
    products.map((p) => `${p[0]},"${p[1]}",${p[2]},${p[3]},"${p[4]}"`).join('\n') + '\n',
  'utf8',
)

// ---------- 用户（含一人多号：约 15 组共用手机号） ----------
const cities = ['成都', '绵阳', '重庆', '西安', '昆明', '杭州', '上海']
const users = []
const sharedPhones = Array.from({ length: 15 }, () => 'p_' + hex(10))
for (let i = 1; i <= 300; i++) {
  const memberId = 'M' + pad(i)
  let phone = 'p_' + hex(10)
  // 一人多号：M0021–M0035 分别与 M0151–M0165 共用同一手机号
  if (i >= 21 && i <= 35) phone = sharedPhones[i - 21]
  if (i >= 151 && i <= 165) phone = sharedPhones[i - 151]
  users.push({
    member_id: memberId,
    phone_hash: phone,
    wecom_external_id: chance(0.7) ? 'wm_' + hex(8) : '',
    unionid: chance(0.5) ? 'u_' + hex(8) : '',
    device_id: chance(0.4) ? 'd_' + hex(8) : '',
    register_date: daysAgo(Math.floor(rand() * 700) + 30),
    member_level: pick(['普通', '普通', '银卡', '金卡']),
    city: pick(cities),
  })
}
const userHeader = 'member_id,phone_hash,wecom_external_id,unionid,device_id,register_date,member_level,city\n'
writeFileSync(
  join(out, 'users.csv'),
  userHeader + users.map((u) => Object.values(u).join(',')).join('\n') + '\n',
  'utf8',
)

// ---------- 订单（前 60 个用户是老客，贡献 60% 订单，这样才會出现高价值用户） ----------
const loyal = users.slice(0, 60)
const orders = []
for (let i = 1; i <= 1000; i++) {
  const u = chance(0.6) ? pick(loyal) : pick(users)
  const p = pick(products)
  const status = chance(0.8) ? 'paid' : chance(0.5) ? 'refunded' : 'cancelled'
  orders.push({
    order_id: 'O' + pad(i),
    member_id: u.member_id,
    order_date: daysAgo(Math.floor(rand() * 400)),
    sku_id: p[0],
    category: p[2],
    amount: (p[3] * (1 + Math.floor(rand() * 2))).toFixed(2),
    status,
  })
}
orders.sort((a, b) => a.order_date.localeCompare(b.order_date))
writeFileSync(
  join(out, 'orders.csv'),
  'order_id,member_id,order_date,sku_id,category,amount,status\n' +
    orders.map((o) => Object.values(o).join(',')).join('\n') + '\n',
  'utf8',
)

// ---------- 企微聊天 ----------
const wecomUsers = users.filter((u) => u.wecom_external_id)
const inMsgs = ['有优惠吗', '这个适合敏感肌吗', '上次买的面膜挺好', '什么时候发货', '宝宝能用吗', '怎么退订', '']
const outMsgs = ['您好，12 月复购券已发送', '这款是敏感肌专用的', '感谢支持']
const chats = []
for (let i = 1; i <= 300; i++) {
  const u = pick(wecomUsers)
  const dir = chance(0.5) ? 'in' : 'out'
  const content = dir === 'in' ? pick(inMsgs) : pick(outMsgs)
  if (!content) continue
  chats.push({
    msg_id: 'C' + pad(i),
    wecom_external_id: u.wecom_external_id,
    msg_time: daysAgo(Math.floor(rand() * 90)) + ' ' + String(9 + Math.floor(rand() * 12)).padStart(2, '0') + ':' + String(Math.floor(rand() * 60)).padStart(2, '0'),
    direction: dir,
    content,
  })
}
// 2 条孤儿聊天：企微 ID 不在 users 表里（离职员工带走的客户）
for (let i = 1; i <= 2; i++) {
  chats.push({ msg_id: 'CX' + i, wecom_external_id: 'wm_orphan_chat' + i, msg_time: daysAgo(10) + ' 10:00', direction: 'in', content: '请问还在吗' })
}
writeFileSync(
  join(out, 'wecom_chats.csv'),
  'msg_id,wecom_external_id,msg_time,direction,content\n' +
    chats.map((c) => `${c.msg_id},${c.wecom_external_id},${c.msg_time},${c.direction},"${c.content}"`).join('\n') + '\n',
  'utf8',
)

// ---------- 工单（按手机号哈希记录，逼你做身份关联） ----------
const ticketTypes = [
  ['complaint', '物流太慢，投诉'],
  ['complaint', '用了面膜不舒服，要求退款'],
  ['complaint', '客服态度差'],
  ['consult', '咨询敏感肌能不能用'],
  ['consult', '问婴儿润肤露成分'],
  ['consult', '问会员积分怎么用'],
  ['after_sale', '申请退货'],
  ['after_sale', '少发了一件'],
]
const ticketTypes7d = [
  ['complaint', '物流太慢，投诉'],
  ['complaint', '用了面膜不舒服，要求退款'],
  ['complaint', '客服态度差'],
  ['complaint', '券没到账，要求补发'],
  ['consult', '咨询敏感肌能不能用'],
  ['after_sale', '申请退货'],
]
const tickets = []
for (let i = 1; i <= 40; i++) {
  const u = pick(users)
  // 前 16 条在 7 天内，其中大部分是投诉；其余在 7–37 天
  const t = i <= 16 ? pick(ticketTypes7d) : pick(ticketTypes)
  const days = i <= 16 ? Math.floor(rand() * 7) : Math.floor(rand() * 30) + 7
  tickets.push({
    ticket_id: 'T' + pad(i),
    phone_hash: u.phone_hash,
    created_at: daysAgo(days),
    type: t[0],
    status: chance(0.5) ? 'open' : 'closed',
    summary: t[1],
  })
}
// 3 条孤儿工单：手机号不在 users 表里（真实项目里常见：客户没注册就投诉了）
for (let i = 41; i <= 43; i++) {
  tickets.push({ ticket_id: 'T' + pad(i), phone_hash: 'p_orphan' + i, created_at: daysAgo(Math.floor(rand() * 6)), type: i === 43 ? 'consult' : 'complaint', status: 'open', summary: '手机号未匹配到会员账号' })
}
tickets.sort((a, b) => a.created_at.localeCompare(b.created_at))
writeFileSync(
  join(out, 'tickets.csv'),
  'ticket_id,phone_hash,created_at,type,status,summary\n' +
    tickets.map((t) => `${t.ticket_id},${t.phone_hash},${t.created_at},${t.type},${t.status},"${t.summary}"`).join('\n') + '\n',
  'utf8',
)

// ---------- 免打扰名单 ----------
const dnd = []
for (let i = 0; i < 20; i++) {
  const u = pick(wecomUsers)
  dnd.push({ wecom_external_id: u.wecom_external_id, added_at: daysAgo(Math.floor(rand() * 200) + 1), reason: pick(['用户要求', '用户要求', '投诉后自动加入']) })
}
// 1 条孤儿名单：企微 ID 不在 users 表里（客户删了好友但名单还在）
dnd.push({ wecom_external_id: 'wm_orphan1', added_at: daysAgo(30), reason: '用户要求' })
writeFileSync(
  join(out, 'dnd.csv'),
  'wecom_external_id,added_at,reason\n' + dnd.map((d) => `${d.wecom_external_id},${d.added_at},"${d.reason}"`).join('\n') + '\n',
  'utf8',
)

console.log('generated in', out)
console.log({ users: users.length, orders: orders.length, chats: chats.length, tickets: tickets.length, dnd: dnd.length })
