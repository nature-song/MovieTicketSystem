const http = require('node:http')
const fs = require('node:fs')

const getJson = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => res(JSON.parse(d))) }).on('error', rej)
})
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

;(async () => {
  const outDir = process.argv[2]
  const t = (await getJson('http://127.0.0.1:9222/json')).find((x) => x.type === 'page')
  const ws = new WebSocket(t.webSocketDebuggerUrl)
  let id = 0
  const p = new Map()
  let consoleErrors = []
  let pageErrors = []

  ws.onmessage = (e) => {
    const m = JSON.parse(e.data)
    if (m.id && p.has(m.id)) { p.get(m.id)(m); p.delete(m.id); return }
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') {
      consoleErrors.push(m.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 200))
    }
    if (m.method === 'Runtime.exceptionThrown') {
      pageErrors.push((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text || '').slice(0, 200))
    }
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') {
      consoleErrors.push(('[network] ' + m.params.entry.text).slice(0, 200))
    }
  }
  await new Promise((r) => (ws.onopen = r))
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; p.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
  const ev = async (e) => (await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value
  const shot = async (n) => {
    const s = await send('Page.captureScreenshot', { format: 'png' })
    fs.writeFileSync(outDir + '\\' + n, Buffer.from(s.result.data, 'base64'))
  }
  const nav = async (u, w = 2500) => {
    consoleErrors = []; pageErrors = []
    await send('Page.navigate', { url: u })
    await sleep(w)
  }
  const report = (label) => {
    const errs = [...new Set([...consoleErrors, ...pageErrors])]
    console.log(`  ${label}: 控制台错误 ${errs.length} 条${errs.length ? ' -> ' + errs.slice(0, 3).join(' | ') : ''}`)
    return errs.length
  }

  await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
  await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false })

  let totalErrors = 0
  console.log('=== 观众端页面检查 ===')

  await nav('http://localhost:5173/', 3000)
  totalErrors += report('首页/影片列表')
  const movieCount = await ev(`document.querySelectorAll('[class*="grid"] a, a[href^="/movie"]').length`)
  console.log('  影片卡片数量:', movieCount)
  await shot('_e2e_home.png')

  // 进入第一部影片
  await ev(`(() => { const a = document.querySelector('a[href^="/movie/"]'); if (a) a.click(); })()`)
  await sleep(2500)
  console.log('  影片详情路径:', await ev(`location.pathname`))
  totalErrors += report('影片详情')
  await shot('_e2e_detail.png')

  // 点击场次进入选座
  const clicked = await ev(`(() => {
    const btns = Array.from(document.querySelectorAll('button, a')).filter(x => /选座|购票|购买/.test(x.innerText));
    if (btns.length) { btns[0].click(); return true; }
    return false;
  })()`)
  await sleep(2500)
  console.log('  进入选座:', clicked, '路径:', await ev(`location.pathname`))
  totalErrors += report('选座页')
  await shot('_e2e_seat.png')

  // 登录页与注册页
  await nav('http://localhost:5173/login', 2000)
  totalErrors += report('登录页')
  await nav('http://localhost:5173/register', 2000)
  totalErrors += report('注册页')

  console.log('\n=== 管理端页面检查 ===')
  await nav('http://localhost:5173/admin/login', 2000)
  totalErrors += report('管理端登录')
  await ev(`(() => {
    const i = document.querySelectorAll('input');
    const s = (e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
    s(i[0], 'admin'); s(i[1], 'admin123');
  })()`)
  await sleep(300)
  await ev(`(() => { const b = Array.from(document.querySelectorAll('button')).find(x => x.innerText.trim() === '登录'); b && b.click(); })()`)
  await sleep(3000)

  const pages = [
    ['/admin', '概览'],
    ['/admin/movies', '影片管理'],
    ['/admin/cinemas', '影院管理'],
    ['/admin/halls', '影厅管理'],
    ['/admin/schedules', '排片管理'],
    ['/admin/orders', '订单管理'],
    ['/admin/refunds', '退票审核'],
    ['/admin/logs', '操作日志'],
    ['/admin/stats', '数据统计'],
    ['/admin/users', '用户管理'],
    ['/admin/comments', '评论管理'],
    ['/admin/accounts', '管理员账号'],
  ]
  for (const [path, name] of pages) {
    await nav('http://localhost:5173' + path, 2800)
    const rows = await ev(`document.querySelectorAll('tbody tr').length`)
    const canvases = await ev(`document.querySelectorAll('canvas').length`)
    const errs = report(name)
    totalErrors += errs
    console.log(`     行数=${rows} 图表=${canvases}`)
  }

  await shot('_e2e_accounts.png')

  console.log(`\n=== 汇总：全站控制台错误 ${totalErrors} 条 ===`)
  ws.close()
})().catch((e) => { console.error('ERR', e.message); process.exit(1) })
