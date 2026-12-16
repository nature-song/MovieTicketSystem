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
  let errors = []
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data)
    if (m.id && p.has(m.id)) { p.get(m.id)(m); p.delete(m.id); return }
    if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception?.description || '').slice(0, 140))
  }
  await new Promise((r) => (ws.onopen = r))
  const send = (m, params = {}) => new Promise((r) => { const i = ++id; p.set(i, r); ws.send(JSON.stringify({ id: i, method: m, params })) })
  const ev = async (e) => (await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value
  const shot = async (n, full = false) => {
    const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: full })
    fs.writeFileSync(outDir + '\\' + n, Buffer.from(s.result.data, 'base64'))
  }
  await send('Page.enable'); await send('Runtime.enable')
  await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false })

  // 登录超管
  await send('Page.navigate', { url: 'http://localhost:5173/admin/login' }); await sleep(2500)
  await ev(`localStorage.removeItem('cinema_admin_token')`)
  await send('Page.reload'); await sleep(2000)
  await ev(`(() => {
    const i = document.querySelectorAll('input');
    const s = (e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
    s(i[0], 'admin'); s(i[1], 'admin123');
  })()`)
  await sleep(400)
  await ev(`(() => { const b = Array.from(document.querySelectorAll('button')).filter(x=>x.innerText.replace(/\s/g,'')==='登录'); b[b.length-1]?.click(); })()`)
  await sleep(3200)

  // 券管理页
  await send('Page.navigate', { url: 'http://localhost:5173/admin/coupons' }); await sleep(3400)
  console.log('菜单含优惠券管理:', await ev(`Array.from(document.querySelectorAll('aside a')).map(a=>a.innerText.trim()).includes('优惠券管理')`))
  console.log('页面标题:', await ev(`document.querySelector('main h2')?.innerText || document.body.innerText.slice(0,40)`))
  console.log('表格行数:', await ev(`document.querySelectorAll('tbody tr').length`))
  console.log('统计列显示:', await ev(`document.body.innerText.includes('已领') && document.body.innerText.includes('已核销优惠')`))
  await shot('_c_list.png')

  // 新建弹窗
  await ev(`(() => { const b = Array.from(document.querySelectorAll('button')).find(x=>x.innerText.trim()==='新建优惠券'); b?.click(); })()`)
  await sleep(900)
  console.log('弹窗出现:', await ev(`document.body.innerText.includes('满减券：满 X 减 Y')`))
  // 填名称
  await ev(`(() => {
    const inp = Array.from(document.querySelectorAll('.n-modal input')).find(i => (i.placeholder||'').includes('例如：周末观影'));
    if (inp) { inp.value = '周末观影满 60 减 15'; inp.dispatchEvent(new Event('input', { bubbles: true })); }
  })()`)
  await sleep(400)
  console.log('名称已填:', await ev(`Array.from(document.querySelectorAll('.n-modal input')).some(i => i.value === '周末观影满 60 减 15')`))
  await shot('_c_form.png')
  await ev(`(() => { const b = Array.from(document.querySelectorAll('.n-modal button')).find(x=>x.innerText.trim()==='创建优惠券'); b?.click(); })()`)
  await sleep(3000)
  console.log('弹窗已关闭:', await ev(`!document.body.innerText.includes('满减券：满 X 减 Y')`))
  console.log('列表出现新券:', await ev(`document.body.innerText.includes('周末观影满 60 减 15')`))
  console.log('新券行内容:', await ev(`Array.from(document.querySelectorAll('tbody tr')).map(r=>r.innerText.replace(/\\n/g,' | ')).find(t=>t.includes('周末观影'))?.slice(0,120) || '无'`))
  await shot('_c_after_create.png')

  // 编辑弹窗（已领取的种子券应锁定权益）
  await ev(`(() => {
    const row = Array.from(document.querySelectorAll('tbody tr')).find(r => r.innerText.includes('全场满 50 减 10'));
    row?.querySelector('button')?.click();
  })()`)
  await sleep(900)
  console.log('编辑弹窗出现:', await ev(`document.body.innerText.includes('编辑优惠券')`))
  console.log('已领取锁定提示:', await ev(`document.body.innerText.includes('已锁定')`))
  await shot('_c_edit_locked.png')
  await ev(`(() => { const b = Array.from(document.querySelectorAll('.n-modal button')).find(x=>x.innerText.trim()==='取消'); b?.click(); })()`)
  await sleep(600)

  // 下架/上架新券
  await ev(`(() => {
    const row = Array.from(document.querySelectorAll('tbody tr')).find(r => r.innerText.includes('周末观影满 60 减 15'));
    const btns = Array.from(row?.querySelectorAll('button') || []);
    const b = btns.find(x => x.innerText.trim() === '下架');
    b?.click();
  })()`)
  await sleep(2200)
  console.log('下架后行状态:', await ev(`Array.from(document.querySelectorAll('tbody tr')).find(r=>r.innerText.includes('周末观影'))?.innerText.replace(/\\n/g,' | ').slice(0,140) || '无'`))
  await ev(`(() => {
    const row = Array.from(document.querySelectorAll('tbody tr')).find(r => r.innerText.includes('周末观影满 60 减 15'));
    const btns = Array.from(row?.querySelectorAll('button') || []);
    const b = btns.find(x => x.innerText.trim() === '上架');
    b?.click();
  })()`)
  await sleep(2200)
  console.log('重新上架后状态:', await ev(`Array.from(document.querySelectorAll('tbody tr')).find(r=>r.innerText.includes('周末观影'))?.innerText.replace(/\\n/g,' | ').slice(0,140) || '无'`))
  await shot('_c_toggled.png')

  // 影院管理员菜单不含优惠券管理
  await ev(`localStorage.removeItem('cinema_admin_token')`)
  await send('Page.navigate', { url: 'http://localhost:5173/admin/login' }); await sleep(2200)
  await ev(`(() => {
    const i = document.querySelectorAll('input');
    const s = (e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
    s(i[0], 'cinema01'); s(i[1], 'admin123');
  })()`)
  await sleep(400)
  await ev(`(() => { const b = Array.from(document.querySelectorAll('button')).filter(x=>x.innerText.replace(/\s/g,'')==='登录'); b[b.length-1]?.click(); })()`)
  await sleep(3200)
  console.log('影院管理员菜单无优惠券管理:', await ev(`!Array.from(document.querySelectorAll('aside a')).map(a=>a.innerText.trim()).includes('优惠券管理')`))
  console.log('影院管理员菜单无管理员账号:', await ev(`!Array.from(document.querySelectorAll('aside a')).map(a=>a.innerText.trim()).includes('管理员账号')`))
  console.log('页面错误数:', [...new Set(errors)].length)
  ws.close()
})().catch((e) => { console.error('ERR', e.message); process.exit(1) })
