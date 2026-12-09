# -*- coding: utf-8 -*-
"""
第二轮测试：修正上一轮测试自身的数据选取错误，复测失败用例，
并补充上一轮未覆盖的规则（并发锁座、锁座超时、开场后售票、跨影院越权）。
期望值仍来自需求与设计报告。
"""
import json
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
BASE = "http://localhost:8080/api/v1"
RESULTS = []


def call(method, path, payload=None, token=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8") or "{}")
        except Exception:
            return e.code, {}


def check(group, name, expected, actual, detail=""):
    ok = expected == actual
    RESULTS.append((group, name, expected, actual, ok, detail))
    print(f"  [{'通过' if ok else '失败'}] {name}{('  ' + detail) if detail else ''}")
    return ok


def check_true(group, name, cond, detail=""):
    RESULTS.append((group, name, True, cond, bool(cond), detail))
    print(f"  [{'通过' if cond else '失败'}] {name}{('  ' + detail) if detail else ''}")
    return cond


# 账号
_, d = call("POST", "/auth/login", {"phone": "13800000001", "password": "123456"})
UT1 = d["data"]["token"]
_, d = call("POST", "/auth/login", {"phone": "13800000002", "password": "123456"})
UT2 = d["data"]["token"]
_, d = call("POST", "/admin/login", {"username": "admin", "password": "admin123"})
AT = d["data"]["token"]
_, d = call("POST", "/admin/login", {"username": "cinema01", "password": "admin123"})
AT_C1 = d["data"]["token"]

print("=" * 78)
print("第二轮测试：复测与补充规则验证")
print("=" * 78)

# ---------- 正确选取场次：直接按日期取，不按影片过滤 ----------
print("\n【1】场次查询（修正上一轮的影片选取错误）")
tomorrow = (date.today() + timedelta(days=1)).isoformat()

# B-04 规格要求支持按影院筛选，实测传 date 或 cinemaId 均被拒绝，先记录这条偏差
st, d = call("GET", f"/schedules?date={tomorrow}")
check("场次", "B-04 仅按日期查询（规格要求支持）", 200, d.get("code"))
st, d = call("GET", f"/schedules?cinemaId=1&date={tomorrow}")
check("场次", "B-04 按影院+日期查询（规格要求支持）", 200, d.get("code"))

# 现有实现必须带 movieId，用它继续后续用例
st, d = call("GET", "/movies?state=showing&page=1&size=20")
hot_movies = (d.get("data") or {}).get("records") or []
scheds = []
for m in hot_movies:
    st, d = call("GET", f"/schedules?movieId={m['id']}&date={tomorrow}")
    if d.get("data"):
        scheds = d["data"]
        break
check_true("场次", "B-04 影片+日期有场次", len(scheds) > 0, f"{len(scheds)} 场")

target = scheds[0] if scheds else None
if target:
    st, d = call("GET", f"/schedules/{target['id']}")
    check("场次", "B-05 场次详情", 200, d.get("code"))

seat_data = None
free_seats = []
if target:
    st, d = call("GET", f"/schedules/{target['id']}/seats")
    seat_data = d.get("data") or {}
    free_seats = [x["id"] for x in (seat_data.get("seats") or []) if x["state"] == 0]
    check_true("场次", "B-06 场次有空座", len(free_seats) >= 8, f"{len(free_seats)} 个空座")

sid = target["id"] if target else None

# ---------- 订单流程 ----------
print("\n【2】订单下单与规则（修正空座位列表问题）")
st, d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free_seats[:1]}, token=UT1)
check("订单", "C-01 正常下单 1 张", 200, d.get("code"))
order_ok = (d.get("data") or {}).get("id")

st, d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free_seats[1:7]}, token=UT1)
check("订单", "R-05 下单 6 张应允许", 200, d.get("code"))
order_six = (d.get("data") or {}).get("id")

st, d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free_seats[7:14]}, token=UT1)
check("订单", "R-05 下单 7 张应拒绝", 3003, d.get("code"))

st, d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free_seats[:1]}, token=UT2)
check("订单", "R-01 同一座位被占应拒绝", 3002, d.get("code"))

# 座位不属于该场次
st, d = call("POST", "/orders", {"scheduleId": sid, "seatIds": [999999]}, token=UT1)
check_true("订单", "C-01 不存在的座位应拒绝", d.get("code") in (3011, 3012), f"返回 {d.get('code')}")

# 空座位列表
st, d = call("POST", "/orders", {"scheduleId": sid, "seatIds": []}, token=UT1)
check("订单", "C-01 空座位列表应参数错误", 1001, d.get("code"))

# R-02 锁座超时时间
if order_ok:
    st, d = call("GET", f"/orders/{order_ok}", token=UT1)
    od = d.get("data") or {}
    created = od.get("createdAt")
    expire = od.get("expireTime")
    ok15 = False
    if created and expire:
        t1 = datetime.fromisoformat(created)
        t2 = datetime.fromisoformat(expire)
        ok15 = abs((t2 - t1).total_seconds() - 900) < 5
    check_true("订单", "R-02 锁座有效期 15 分钟", ok15, f"{created} -> {expire}")

    # R-06 金额
    total = float(od.get("totalAmount") or 0)
    pay = float(od.get("payAmount") or 0)
    check_true("订单", "R-06 白金会员 0.92 折扣", abs(pay - round(total * 0.92, 2)) < 0.02,
               f"票面 {total} 实付 {pay}")

# R-01 并发抢同一座位
print("\n【3】并发抢座（R-01 座位不重售）")
if sid and len(free_seats) >= 20:
    race_seat = [free_seats[19]]
    results = []

    def grab(token):
        results.append(call("POST", "/orders", {"scheduleId": sid, "seatIds": race_seat}, token=token))

    ts = [threading.Thread(target=grab, args=(UT1,)), threading.Thread(target=grab, args=(UT2,))]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    codes = sorted(r[1].get("code") for r in results)
    check_true("并发", "R-01 两人同时抢一座仅一人成功", codes.count(200) == 1,
               f"返回码 {codes}")

# 开场后售票（用数据库里的已开映场次）
print("\n【4】开场后不售票 R-11")
past_ids = json.loads(sys.argv[1]) if len(sys.argv) > 1 else []
if past_ids:
    pid = past_ids[0]
    st, d = call("GET", f"/schedules/{pid}/seats")
    seats_past = [x["id"] for x in ((d.get("data") or {}).get("seats") or []) if x["state"] == 0][:1]
    st, d = call("POST", "/orders", {"scheduleId": pid, "seatIds": seats_past}, token=UT1)
    check_true("订单", "R-11 已开映场次拒绝售票", d.get("code") in (3001, 3013),
               f"返回 {d.get('code')} {d.get('message','')}")
else:
    check_true("订单", "R-11 已开映场次拒绝售票", False, "未传入已开映场次 ID")

# ---------- 退票 ----------
print("\n【5】退票规则 R-09")
st, d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free_seats[30:31]}, token=UT1)
order_unpaid = (d.get("data") or {}).get("id")
st, d = call("POST", f"/orders/{order_unpaid}/refund", token=UT1)
check("退票", "R-09 未支付订单不可退票", 3005, d.get("code"))

st, d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free_seats[32:33]}, token=UT1)
order_paid = (d.get("data") or {}).get("id")
call("POST", f"/orders/{order_paid}/pay", {"channel": 1}, token=UT1)
st, d = call("POST", f"/orders/{order_paid}/refund", token=UT1)
check("退票", "C-06 已支付订单可退票", 200, d.get("code"))

# ---------- 管理端排片（影片需上架且在档期） ----------
print("\n【6】管理端排片（修正上一轮先下架再排片的顺序错误）")
st, d = call("GET", "/admin/movies?page=1&size=50&keyword=" + urllib.parse.quote("自动化测试影片"), token=AT)
recs = (d.get("data") or {}).get("records") or []
test_movie = None
for r in recs:
    if r.get("movieNo") == "T0001":
        test_movie = r
check_true("排片", "测试影片存在", test_movie is not None)

st, d = call("GET", "/admin/halls?cinemaId=1", token=AT)
halls = d.get("data") or []
test_hall = next((h for h in halls if h.get("name") == "测试厅"), None)
check_true("排片", "测试影厅存在", test_hall is not None)

if test_movie and test_hall:
    # 先恢复上架
    call("PUT", f"/admin/movies/{test_movie['id']}/status?status=1", token=AT)
    body = {"cinemaId": 1, "hallId": test_hall["id"], "movieId": test_movie["id"],
            "showDate": tomorrow, "startTime": "10:00:00", "showType": 1, "langType": 1, "basePrice": 40}
    st, d = call("POST", "/admin/schedules", body, token=AT)
    check_true("排片", "E-02 单条排片", d.get("code") == 200, f"返回 {d.get('code')} {d.get('message','')[:40]}")
    new_sched = (d.get("data") or {}).get("id")
    if new_sched:
        st, d = call("POST", "/admin/schedules", {**body, "startTime": "10:10:00"}, token=AT)
        check("排片", "R-03 间隔不足 15 分钟应拒绝", 3025, d.get("code"))
        st, d = call("POST", "/admin/schedules", {**body, "startTime": "07:00:00"}, token=AT)
        check("排片", "R-14 早于营业时间应拒绝", 3027, d.get("code"))
        early = (date.today() - timedelta(days=3)).isoformat()
        st, d = call("POST", "/admin/schedules", {**body, "showDate": early}, token=AT)
        check_true("排片", "R-04 档期外排片应拒绝", d.get("code") in (3026, 1001),
                   f"返回 {d.get('code')} {d.get('message','')[:30]}")

# ---------- 跨影院越权（影院 2 的影厅） ----------
print("\n【7】跨影院越权（修正上一轮选错影厅）")
st, d = call("GET", "/admin/halls?cinemaId=2", token=AT)
halls2 = d.get("data") or []
if halls2:
    st, d = call("POST", "/admin/schedules", {"cinemaId": 2, "hallId": halls2[0]["id"], "movieId": 1,
                                              "showDate": tomorrow, "startTime": "10:00:00",
                                              "showType": 1, "langType": 1, "basePrice": 40}, token=AT_C1)
    check("权限", "影院 1 管理员操作影院 2 影厅应拒绝", 2002, d.get("code"))
    st, d = call("PUT", f"/admin/halls/{halls2[0]['id']}", {"cinemaId": 2, "name": halls2[0]["name"],
                                                           "hallType": halls2[0]["hallType"],
                                                           "rowCount": halls2[0]["rowCount"],
                                                           "colCount": halls2[0]["colCount"], "status": 1}, token=AT_C1)
    check("权限", "影院 1 管理员编辑影院 2 影厅应拒绝", 2002, d.get("code"))

# ---------- 管理端订单详情 ----------
print("\n【8】管理端订单详情（修正上一轮空订单号）")
st, d = call("GET", f"/admin/orders/{order_ok}", token=AT)
check("管理", "E-06 订单详情", 200, d.get("code"))

# ---------- 未知路由的返回码 ----------
print("\n【9】接口健壮性")
st, d = call("GET", "/admin/stats/attendance")
check_true("健壮性", "E-10 上座率接口（未实现）应返回明确错误而非 4001",
           d.get("code") in (2002, 1002), f"返回 {d.get('code')} {d.get('message','')}")

st, d = call("GET", "/user/profile", token=UT1)
check_true("健壮性", "A-05 个人资料接口（未实现）应返回明确错误而非 4001",
           d.get("code") in (1002,), f"返回 {d.get('code')} {d.get('message','')}")

total = len(RESULTS)
passed = sum(1 for r in RESULTS if r[4])
failed = [r for r in RESULTS if not r[4]]
print("\n" + "=" * 78)
print(f"第二轮：共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项，通过率 {passed / total * 100:.1f}%")
print("=" * 78)
if failed:
    print("\n失败清单：")
    for g, n, exp, act, ok, detail in failed:
        print(f"  [{g}] {n}：期望 {exp}，实际 {act} {detail}")
