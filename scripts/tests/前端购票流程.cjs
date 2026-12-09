const http = require('node:http')
const fs = require('node:fs')

const getJson = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => res(JSON.parse(d))) }).on('error', rej)
})
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

;(async () => {
  const outDir = process.argv[2]
  const sid = process.argv[3]
  const t = (await getJson('http://127.0.0.1:9222/json')).find((x) => x.type === 'page')
  const ws = new WebSocket(t.webSocketDebuggerUrl)
  let id = 0
  const p = new Map()
  const errors = []
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data)
    if (m.id && p.has(m.id)) { p.get(m.id)(m); p.delete(m.id); return }
    if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception?.description || '').slice(0, 160))
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push('[net] ' + m.params.entry.text.slice(0, 160))
  }
  await new Promise((r) => (ws.onopen = r))
  const send = (m, params = {}) => new Promise((r) => { const i = ++id; p.set(i, r); ws.send(JSON.stringify({ id: i, method: m, params })) })
  const ev = async (e) => (await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value
  const shot = async (n) => {
    const s = await send('Page.captureScreenshot', { format: 'png' })
    fs.writeFileSync(outDir + '\\' + n, Buffer.from(s.result.data, 'base64'))
  }

  await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
  await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false })

  // 确保已登录
  await send('Page.navigate', { url: 'http://localhost:5173/' })
  await sleep(2000)
  const logged = await ev(`!!localStorage.getItem('cinema_token')`)
  console.log('已登录:', logged)
  if (!logged) {
    await send('Page.navigate', { url: 'http://localhost:5173/login' })
    await sleep(2000)
    await ev(`(() => {
      const i = document.querySelectorAll('input');
      const s = (e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
      s(i[0], '13800000001'); s(i[1], '123456');
    })()`)
    await sleep(300)
    await ev(`(() => { const b = Array.from(document.querySelectorAll('button')).find(x => /登录/.test(x.innerText)); b && b.click(); })()`)
    await sleep(3000)
  }

  console.log('\n=== 选座页 ===')
  await send('Page.navigate', { url: `http://localhost:5173/schedules/${sid}/seats` })
  await sleep(2800)
  console.log('路径:', await ev(`location.pathname`))
  const seatCount = await ev(`document.querySelectorAll('button[title]').length`)
  const enabled = await ev(`document.querySelectorAll('button[title]:not([disabled])').length`)
  console.log('座位总数:', seatCount, '可选座位:', enabled)
  await shot('_flow_seat.png')

  const picked = await ev(`(() => {
    const btns = Array.from(document.querySelectorAll('button[title]:not([disabled])'));
    if (btns.length < 2) return 0;
    btns[0].click(); btns[5].click();
    return 2;
  })()`)
  await sleep(700)
  console.log('已选座:', picked, '| 页面含已选提示:', await ev(`/已选|合计|总价|Selected|Total/i.test(document.body.innerText)`))

  const submitText = await ev(`(() => {
    const b = Array.from(document.querySelectorAll('button')).find(x => /确认|提交|下单|立即购买|去支付|Confirm|Submit|Book|Checkout|Pay/i.test(x.innerText));
    if (!b) return null;
    const txt = b.innerText.trim(); b.click(); return txt;
  })()`)
  console.log('提交按钮:', submitText)
  await sleep(3500)
  console.log('下单后路径:', await ev(`location.pathname`))
  await shot('_flow_after_order.png')
  console.log('页面内容片段:', (await ev(`document.body.innerText.replace(/\\n/g, ' | ').slice(0, 200)`)) || '')

  console.log('\n控制台错误:', errors.length ? [...new Set(errors)].slice(0, 4) : '无')
  ws.close()
})().catch((e) => { console.error('ERR', e.message); process.exit(1) })
