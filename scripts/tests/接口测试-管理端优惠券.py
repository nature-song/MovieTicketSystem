# -*- coding: utf-8 -*-
"""管理端优惠券模块接口测试（含权限、校验、领取、编辑锁定、上下架、核销统计、日志）"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
BASE = "http://localhost:8080/api/v1"
R = []
created_ids = []
CREATED = []


def api(method, path, payload=None, token=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode() or "{}")
        except Exception:
            return {}


def ck(name, cond, detail=""):
    R.append((name, cond, detail))
    print(f"  [{'通过' if cond else '失败'}] {name}{('  ' + detail) if detail else ''}")


def ts(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


now = datetime.now()
start = ts(now - timedelta(minutes=5))
end = ts(now + timedelta(days=30))

AT = api("POST", "/admin/login", {"username": "admin", "password": "admin123"})["data"]["token"]
CA = api("POST", "/admin/login", {"username": "cinema01", "password": "admin123"})["data"]["token"]
UT = api("POST", "/auth/login", {"phone": "13800000002", "password": "123456"})["data"]["token"]
UT3 = api("POST", "/auth/login", {"phone": "13800000003", "password": "123456"})["data"]["token"]

print("=" * 70)
print("一、权限与列表")
print("=" * 70)
r = api("GET", "/admin/coupons", token=AT)
ck("超管查看券列表", r.get("code") == 200, f"{r.get('code')}")
seed = (r.get("data") or {}).get("records") or []
ck("列表含种子券", len(seed) >= 4, f"{len(seed)} 条，total={r.get('data', {}).get('total')}")
if seed:
    s = seed[0]
    ck("列表返回统计字段", all(k in s for k in ("claimedCount", "usedCount", "discountTotal", "state")),
       f"state={s.get('state')} claimed={s.get('claimedCount')}")

r = api("GET", "/admin/coupons", token=CA)
ck("影院管理员无权访问（2002）", r.get("code") == 2002, f"{r.get('code')} {r.get('message','')}")
r = api("GET", "/admin/coupons", token=UT)
ck("用户令牌不可访问管理端（2001/2002）", r.get("code") in (2001, 2002), f"{r.get('code')}")

print()
print("=" * 70)
print("二、新建券（三种类型）")
print("=" * 70)

# 满减券
r = api("POST", "/admin/coupons", {
    "name": "测试满减券-满60减15", "couponType": 1, "faceValue": 15, "minAmount": 60,
    "validStart": start, "validEnd": end, "totalQty": 50, "scopeType": 0, "status": 1,
}, AT)
ck("新建满减券", r.get("code") == 200, f"{r.get('code')} {r.get('message','')}")
full = r.get("data") or {}
if full:
    created_ids.append(full["id"])
    CREATED.append(full)
    ck("券编号自动生成 CP 开头", (full.get("couponNo") or "").startswith("CP") and len(full["couponNo"]) == 12,
       full.get("couponNo"))
    ck("新建后立即上架（state=1）", full.get("state") == 1)
    ck("剩余数量 = 发行总量", full.get("remainQty") == 50)

# 折扣券
r = api("POST", "/admin/coupons", {
    "name": "测试折扣券-8.5折", "couponType": 2, "faceValue": 0, "discountRate": 0.85, "minAmount": 40,
    "validStart": start, "validEnd": end, "totalQty": 30, "scopeType": 0, "status": 1,
}, AT)
ck("新建折扣券", r.get("code") == 200, f"{r.get('code')} {r.get('message','')}")
disc = r.get("data") or {}
if disc:
    created_ids.append(disc["id"])
    CREATED.append(disc)
    ck("折扣券面额为 0、折扣率保存正确", float(disc.get("faceValue")) == 0 and abs(float(disc.get("discountRate")) - 0.85) < 1e-9,
       f"face={disc.get('faceValue')} rate={disc.get('discountRate')}")

# 立减券
r = api("POST", "/admin/coupons", {
    "name": "测试立减券-立减5元", "couponType": 3, "faceValue": 5, "minAmount": 0,
    "validStart": start, "validEnd": end, "totalQty": 20, "scopeType": 0, "status": 1,
}, AT)
ck("新建立减券", r.get("code") == 200, f"{r.get('code')} {r.get('message','')}")
flat = r.get("data") or {}
if flat:
    created_ids.append(flat["id"])
    CREATED.append(flat)
    ck("立减券门槛为 0", float(flat.get("minAmount")) == 0)

# 指定影片券
movies = api("GET", "/admin/movies?page=1&size=50", token=AT).get("data", {}).get("records") or []
movie_id = next((m["id"] for m in movies if m["title"] == "盗梦空间"), movies[0]["id"])
r = api("POST", "/admin/coupons", {
    "name": "测试指定影片券", "couponType": 1, "faceValue": 8, "minAmount": 40,
    "validStart": start, "validEnd": end, "totalQty": 10, "scopeType": 1, "movieId": movie_id, "status": 0,
}, AT)
ck("新建指定影片券（暂不上架）", r.get("code") == 200, f"{r.get('code')} {r.get('message','')}")
spec = r.get("data") or {}
if spec:
    created_ids.append(spec["id"])
    CREATED.append(spec)
    ck("暂不上架状态为 0（state=3 已停发）", spec.get("status") == 0 and spec.get("state") == 3)
    ck("返回影片名", spec.get("movieTitle") == "盗梦空间", str(spec.get("movieTitle")))

# 未来生效券
future_start = ts(now + timedelta(days=3))
future_end = ts(now + timedelta(days=10))
r = api("POST", "/admin/coupons", {
    "name": "测试未开始券", "couponType": 3, "faceValue": 3, "minAmount": 0,
    "validStart": future_start, "validEnd": future_end, "totalQty": 5, "scopeType": 0, "status": 1,
}, AT)
ck("新建未来生效券", r.get("code") == 200)
future = r.get("data") or {}
if future:
    created_ids.append(future["id"])
    CREATED.append(future)
    ck("未开始券 state=0", future.get("state") == 0)

print()
print("=" * 70)
print("三、新建校验")
print("=" * 70)
bad = [
    ("满减金额大于门槛", {"name": "坏券", "couponType": 1, "faceValue": 80, "minAmount": 50, "validStart": start, "validEnd": end, "totalQty": 10}, 1001),
    ("满减缺少门槛", {"name": "坏券", "couponType": 1, "faceValue": 10, "minAmount": 0, "validStart": start, "validEnd": end, "totalQty": 10}, 1001),
    ("折扣超出范围", {"name": "坏券", "couponType": 2, "discountRate": 1.2, "minAmount": 0, "validStart": start, "validEnd": end, "totalQty": 10}, 1001),
    ("结束时间早于开始", {"name": "坏券", "couponType": 3, "faceValue": 5, "minAmount": 0, "validStart": end, "validEnd": start, "totalQty": 10}, 1001),
    ("结束时间已过期", {"name": "坏券", "couponType": 3, "faceValue": 5, "minAmount": 0, "validStart": ts(now - timedelta(days=10)), "validEnd": ts(now - timedelta(days=1)), "totalQty": 10}, 1001),
    ("指定影片未选片", {"name": "坏券", "couponType": 3, "faceValue": 5, "minAmount": 0, "validStart": start, "validEnd": end, "totalQty": 10, "scopeType": 1}, 1001),
    ("影片不存在", {"name": "坏券", "couponType": 3, "faceValue": 5, "minAmount": 0, "validStart": start, "validEnd": end, "totalQty": 10, "scopeType": 1, "movieId": 999999}, 1001),
    ("发行总量为 0", {"name": "坏券", "couponType": 3, "faceValue": 5, "minAmount": 0, "validStart": start, "validEnd": end, "totalQty": 0}, 1001),
    ("名称为空", {"name": "", "couponType": 3, "faceValue": 5, "minAmount": 0, "validStart": start, "validEnd": end, "totalQty": 10}, 1001),
]
for name, body, exp in bad:
    r = api("POST", "/admin/coupons", body, AT)
    ck(f"校验：{name}", r.get("code") == exp, f"返回 {r.get('code')} {r.get('message','')}")
ck("校验失败未产生脏数据", api("GET", "/admin/coupons?keyword=" + urllib.parse.quote("坏券") + "", token=AT).get("data", {}).get("total") == 0)

print()
print("=" * 70)
print("四、领券中心可见性与领取")
print("=" * 70)
claimable = api("GET", "/coupons/claimable", token=UT).get("data") or []
names = [c["name"] for c in claimable]
ck("上架满减券出现在领券中心", "测试满减券-满60减15" in names)
ck("暂不上架券不可见", "测试指定影片券" not in names)
ck("未开始券不可见", "测试未开始券" not in names)
ck("种子券仍可领取", any("全场满 50 减 10" == n for n in names))

# 用户2 领取满减券
r = api("POST", f"/coupons/{full['id']}/claim", token=UT)
ck("用户领取满减券", r.get("code") == 200, f"{r.get('code')} {r.get('message','')}")
r = api("POST", f"/coupons/{full['id']}/claim", token=UT)
ck("重复领取被拒", r.get("code") == 3007, f"{r.get('code')} {r.get('message','')}")

row = next((c for c in (api("GET", "/admin/coupons?keyword=" + urllib.parse.quote("测试满减券") + "", token=AT).get("data", {}).get("records") or []) if c["id"] == full["id"]), {})
ck("领取后统计正确（已领 1 / 剩余 49）", row.get("claimedCount") == 1 and row.get("remainQty") == 49,
   f"claimed={row.get('claimedCount')} remain={row.get('remainQty')}")

print()
print("=" * 70)
print("五、编辑锁定规则")
print("=" * 70)
# 已领取：改权益字段应拒绝
r = api("PUT", f"/admin/coupons/{full['id']}", {
    "name": "测试满减券-改名", "couponType": 1, "faceValue": 20, "minAmount": 60,
    "validStart": start, "validEnd": end, "totalQty": 50, "scopeType": 0,
}, AT)
ck("已领取后改面额被拒", r.get("code") == 1001, f"{r.get('code')} {r.get('message','')}")

# 已领取：缩短有效期被拒
short_end = ts(now + timedelta(days=5))
r = api("PUT", f"/admin/coupons/{full['id']}", {
    "name": "测试满减券-改名", "couponType": 1, "faceValue": 15, "minAmount": 60,
    "validStart": start, "validEnd": short_end, "totalQty": 50, "scopeType": 0,
}, AT)
ck("已领取后缩短有效期被拒", r.get("code") == 1001, f"{r.get('code')} {r.get('message','')}")

# 已领取：减少总量被拒
r = api("PUT", f"/admin/coupons/{full['id']}", {
    "name": "测试满减券-改名", "couponType": 1, "faceValue": 15, "minAmount": 60,
    "validStart": start, "validEnd": end, "totalQty": 40, "scopeType": 0,
}, AT)
ck("已领取后减少总量被拒", r.get("code") == 1001, f"{r.get('code')} {r.get('message','')}")

# 已领取：改名 + 延长 + 追加允许
new_end = ts(now + timedelta(days=60))
r = api("PUT", f"/admin/coupons/{full['id']}", {
    "name": "测试满减券-已改名", "couponType": 1, "faceValue": 15, "minAmount": 60,
    "validStart": start, "validEnd": new_end, "totalQty": 80, "scopeType": 0,
}, AT)
ck("已领取后可改名+延长+追加", r.get("code") == 200, f"{r.get('code')} {r.get('message','')}")
if r.get("code") == 200:
    d = r["data"]
    ck("追加后剩余 = 80 - 1 = 79", d.get("remainQty") == 79 and d.get("name") == "测试满减券-已改名",
       f"name={d.get('name')} remain={d.get('remainQty')}")

# 未领取的券可自由改权益
r = api("PUT", f"/admin/coupons/{disc['id']}", {
    "name": "测试折扣券-改7.5折", "couponType": 2, "faceValue": 0, "discountRate": 0.75, "minAmount": 30,
    "validStart": start, "validEnd": end, "totalQty": 30, "scopeType": 0,
}, AT)
ck("未领取的券可改折扣与门槛", r.get("code") == 200 and abs(float((r.get("data") or {}).get("discountRate", 0)) - 0.75) < 1e-9,
   f"{r.get('code')}")

print()
print("=" * 70)
print("六、上下架")
print("=" * 70)
r = api("PUT", f"/admin/coupons/{full['id']}/status?status=0", None, AT)
ck("下架满减券", r.get("code") == 200)
names = [c["name"] for c in (api("GET", "/coupons/claimable", token=UT3).get("data") or [])]
ck("下架后领券中心不可见", "测试满减券-已改名" not in names)
r = api("PUT", f"/admin/coupons/{full['id']}/status?status=1", None, AT)
ck("重新上架", r.get("code") == 200)
names = [c["name"] for c in (api("GET", "/coupons/claimable", token=UT3).get("data") or [])]
ck("上架后领券中心恢复可见", "测试满减券-已改名" in names)

# 已过期券不能上架：把未来券改成已过期（直接 SQL 制造），再尝试上架
import subprocess
MYSQL = r"D:\mysql\MySQL Server 8.0\bin\mysql.exe"
subprocess.run([MYSQL, "-u", "root", "-p123456", "-e",
                f"USE cinema_booking; UPDATE t_coupon SET valid_start = NOW() - INTERVAL 2 DAY, valid_end = NOW() - INTERVAL 1 DAY WHERE id = {future['id']};"],
               capture_output=True)
import subprocess as _sp
_chk = _sp.run([MYSQL, "-u", "root", "-p123456", "-N", "-e",
                f"SELECT valid_end < NOW() FROM cinema_booking.t_coupon WHERE id = {future['id']};"],
               capture_output=True, text=True)
print("   过期测试数据准备:", _chk.stdout.strip() or _chk.stderr.strip()[:80])
r = api("PUT", f"/admin/coupons/{future['id']}/status?status=1", None, AT)
ck("已过期券不能上架", r.get("code") == 1001, f"{r.get('code')} {r.get('message','')}")

print()
print("=" * 70)
print("七、下单核销后的统计")
print("=" * 70)
# 用已领取的满减券下单：找明天场次与空座
tomorrow = (date.today() + timedelta(days=1)).isoformat()
sched = api("GET", f"/schedules?date={tomorrow}").get("data") or []
if not sched:
    sched = api("GET", f"/schedules?date={date.today().isoformat()}").get("data") or []
sid = sched[0]["id"]
seats = api("GET", f"/schedules/{sid}/seats")["data"]["seats"]
free = [s["id"] for s in seats if s["state"] == 0][:2]
uc = api("GET", "/user/coupons?status=0", token=UT).get("data") or []
my_uc = next((u for u in uc if u["couponId"] == full["id"]), None)
ck("用户券包中有新券", my_uc is not None)
if my_uc and free:
    r = api("POST", "/orders", {"scheduleId": sid, "seatIds": free, "userCouponId": my_uc["id"]}, UT)
    ck("使用新券下单", r.get("code") == 200, f"{r.get('code')} {r.get('message','')}")
    order = r.get("data") or {}
    if order:
        ck("券抵扣生效", float(order.get("couponAmount", 0)) == 15, f"couponAmount={order.get('couponAmount')}")
        r2 = api("POST", f"/orders/{order['id']}/pay", {"channel": 1}, UT)
        ck("支付成功", r2.get("code") == 200)
        row = next((c for c in (api("GET", "/admin/coupons?keyword=" + urllib.parse.quote("测试满减券") + "", token=AT).get("data", {}).get("records") or []) if c["id"] == full["id"]), {})
        ck("已用数量 +1", row.get("usedCount") == 1, f"used={row.get('usedCount')}")
        ck("核销优惠金额 = 15", abs(float(row.get("discountTotal", 0)) - 15) < 1e-9, f"{row.get('discountTotal')}")
        ck("关联订单数 = 1", row.get("orderCount") == 1, f"{row.get('orderCount')}")

print()
print("=" * 70)
print("八、操作日志")
print("=" * 70)
logs = api("GET", "/admin/logs?page=1&size=50", token=AT).get("data", {}).get("records") or []
types = {l["opType"] for l in logs}
ck("记录 COUPON_CREATE", "COUPON_CREATE" in types)
ck("记录 COUPON_UPDATE", "COUPON_UPDATE" in types)
ck("记录 COUPON_STATUS", "COUPON_STATUS" in types)

total = len(R)
passed = sum(1 for x in R if x[1])
failed = [x for x in R if not x[1]]
print()
print("=" * 70)
print(f"共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项")
for n, ok, det in failed:
    print(f"  失败: {n} {det}")

# 输出创建的券 id，供清理
print("CREATED_IDS=" + ",".join(str(x) for x in created_ids))
