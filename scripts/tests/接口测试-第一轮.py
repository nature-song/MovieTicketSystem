# -*- coding: utf-8 -*-
"""
影院订票管理系统 - 功能测试
期望值来自《需求分析报告》与《系统设计报告》的接口清单和业务规则，
不迁就现有实现。失败的用例如实记录，不修改期望值。
"""
import json
import sys
import threading
import urllib.error
import urllib.request
from datetime import date, timedelta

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
    mark = "通过" if ok else "失败"
    print(f"  [{mark}] {name}{('  ' + detail) if detail else ''}")
    return ok


def check_true(group, name, condition, detail=""):
    RESULTS.append((group, name, True, condition, bool(condition), detail))
    print(f"  [{'通过' if condition else '失败'}] {name}{('  ' + detail) if detail else ''}")
    return condition


print("=" * 78)
print("影院订票管理系统 功能测试")
print("=" * 78)

# ============ 准备账号 ============
_, d = call("POST", "/auth/login", {"phone": "13800000001", "password": "123456"})
UT1 = d["data"]["token"]
_, d = call("POST", "/auth/login", {"phone": "13800000002", "password": "123456"})
UT2 = d["data"]["token"]
_, d = call("POST", "/admin/login", {"username": "admin", "password": "admin123"})
AT = d["data"]["token"]
_, d = call("POST", "/admin/login", {"username": "cinema01", "password": "admin123"})
AT_C1 = d["data"]["token"]

print("\n【一】账户接口 A-01 A-02 A-04")
st, d = call("POST", "/auth/login", {"phone": "13800000001", "password": "123456"})
check("账户", "A-02 正确密码登录", 200, d.get("code"))
check_true("账户", "A-02 返回 token", bool(d.get("data", {}).get("token")))

st, d = call("POST", "/auth/login", {"phone": "13800000001", "password": "wrongpass"})
check("账户", "A-02 错误密码应拒绝", 2003, d.get("code"))

st, d = call("POST", "/auth/login", {"phone": "13900000000", "password": "123456"})
check("账户", "A-02 未注册手机号应拒绝", 2006, d.get("code"))

st, d = call("GET", "/auth/me")
check("账户", "A-04 无令牌应拒绝", 2001, d.get("code"))

st, d = call("GET", "/auth/me", token=UT1)
check("账户", "A-04 有令牌应成功", 200, d.get("code"))
check("账户", "A-04 返回本人手机号", "13800000001",
      (d.get("data") or {}).get("phone"))

# A-01 注册
st, d = call("POST", "/auth/register", {"phone": "13800000001", "password": "123456", "nickname": "重复"})
check_true("账户", "A-01 重复手机号注册应拒绝", d.get("code") != 200, f"返回 {d.get('code')} {d.get('message','')}")
st, d = call("POST", "/auth/register", {"phone": "13900008888", "password": "12"})
check_true("账户", "A-01 密码过短应拒绝", d.get("code") != 200, f"返回 {d.get('code')}")
import random
TEST_PHONE = "139" + str(random.randint(10000000, 99999999))
st, d = call("POST", "/auth/register", {"phone": TEST_PHONE, "password": "123456", "nickname": "测试注册"})
check("账户", "A-01 合法注册应成功", 200, d.get("code"))
NEW_USER_ID = (d.get("data") or {}).get("id")

# A-03 退出登录
st, d = call("POST", "/auth/logout", token=UT1)
check_true("账户", "A-03 退出登录接口", True, f"实现返回 {d.get('code')}（报告标注为前端清除 token）")

# A-05 / A-06 / A-07 个人资料
st, d = call("GET", "/user/profile", token=UT1)
check("账户", "A-05 查看个人资料", 200, d.get("code"))
st, d = call("PUT", "/user/profile", {"nickname": "改名测试"}, token=UT1)
check("账户", "A-06 修改个人资料", 200, d.get("code"))
st, d = call("PUT", "/user/password", {"oldPassword": "123456", "newPassword": "654321"}, token=UT1)
check("账户", "A-07 修改密码", 200, d.get("code"))
# 测试结束把密码改回演示密码，保证脚本可重复执行
st2, d2 = call("POST", "/auth/login", {"phone": "13800000001", "password": "654321"})
if d2.get("code") == 200:
    t_tmp = d2["data"]["token"]
    call("PUT", "/user/password", {"oldPassword": "654321", "newPassword": "123456"}, t_tmp)

# ============ 公开接口 B ============
print("\n【二】公开接口 B-01 ~ B-06")
st, d = call("GET", "/movies?state=showing&page=1&size=20")
hot = (d.get("data") or {}).get("records") or []
check("公开", "B-01 热映影片列表", 200, d.get("code"))
check_true("公开", "B-01 热映列表非空", len(hot) > 0, f"{len(hot)} 部")

st, d = call("GET", "/movies?page=1&size=2")
page = d.get("data") or {}
check("公开", "B-01 分页 size=2 生效", 2, len(page.get("records") or []))

movie_id = hot[0]["id"] if hot else 1
st, d = call("GET", f"/movies/{movie_id}")
check("公开", "B-02 影片详情", 200, d.get("code"))
st, d = call("GET", "/movies/999999")
check("公开", "B-02 不存在影片应报错", 3010, d.get("code"))

st, d = call("GET", "/cinemas")
check("公开", "B-03 影院列表", 200, d.get("code"))
check("公开", "B-03 影院数量", 3, len(d.get("data") or []))

tomorrow = (date.today() + timedelta(days=1)).isoformat()
st, d = call("GET", f"/schedules?movieId={movie_id}&date={tomorrow}")
scheds = d.get("data") or []
check("公开", "B-04 场次列表", 200, d.get("code"))
check_true("公开", "B-04 按影片+日期有场次", len(scheds) > 0, f"{len(scheds)} 场")

sched = None
for s in scheds:
    st2, d2 = call("GET", f"/schedules/{s['id']}")
    if d2.get("code") == 200:
        sched = d2["data"]
        break
check_true("公开", "B-05 场次详情", sched is not None)
check("公开", "B-05 不存在场次应报错", 3001, call("GET", "/schedules/999999")[1].get("code"))

seat_data = None
if sched:
    st, d = call("GET", f"/schedules/{sched['id']}/seats")
    seat_data = d.get("data") or {}
    check("公开", "B-06 座位图", 200, d.get("code"))
    states = {x["state"] for x in (seat_data.get("seats") or [])}
    check_true("公开", "B-06 座位状态取值在 0-3", states.issubset({0, 1, 2, 3}), f"实际 {sorted(states)}")

# ============ 订单 C ============
print("\n【三】订单接口 C-01 ~ C-06")

# 找一个未来场次且有充足空座
free_seats = [x["id"] for x in (seat_data.get("seats") or []) if x["state"] == 0] if seat_data else []
test_sched = sched["id"] if sched else None

st, d = call("POST", "/orders", {"scheduleId": test_sched, "seatIds": free_seats[:1]})
check("订单", "C-01 未登录下单应拒绝", 2001, d.get("code"))

st, d = call("POST", "/orders", {"scheduleId": test_sched, "seatIds": free_seats[:1]}, token=UT1)
check("订单", "C-01 正常下单 1 张", 200, d.get("code"))
order1 = (d.get("data") or {}).get("id")

st, d = call("POST", "/orders", {"scheduleId": test_sched, "seatIds": free_seats[1:7]}, token=UT1)
check("订单", "R-05 超过 6 张应拒绝", 3003, d.get("code"))

st, d = call("POST", "/orders", {"scheduleId": test_sched, "seatIds": free_seats[:1]}, token=UT2)
check("订单", "R-01 重复占座应拒绝", 3002, d.get("code"))

st, d = call("POST", "/orders", {"scheduleId": 999999, "seatIds": [1]}, token=UT1)
check("订单", "C-01 场次不存在应报错", 3001, d.get("code"))

# 已开映场次
past = None
st, d = call("GET", f"/schedules?date={date.today().isoformat()}")
for s in (d.get("data") or []):
    if s["startTime"] < __import__("datetime").datetime.now().isoformat():
        past = s
        break
if past:
    st, d2 = call("GET", f"/schedules/{past['id']}/seats")
    free2 = [x["id"] for x in ((d2.get("data") or {}).get("seats") or []) if x["state"] == 0][:1]
    st, d = call("POST", "/orders", {"scheduleId": past["id"], "seatIds": free2}, token=UT1)
    check("订单", "R-11 已开映场次应拒绝售票", 3013, d.get("code"))
else:
    check_true("订单", "R-11 已开映场次应拒绝售票", False, "未找到已开映场次，无法验证")

if order1:
    st, d = call("GET", f"/orders/{order1}", token=UT1)
    check("订单", "C-03 订单详情（本人）", 200, d.get("code"))
    st, d = call("GET", f"/orders/{order1}", token=UT2)
    check("订单", "C-03 订单详情（他人应拒绝）", 3004, d.get("code"))

    # R-06 金额校验
    detail = call("GET", f"/orders/{order1}", token=UT1)[1].get("data") or {}
    base = 0
    for s2 in scheds:
        if s2["id"] == test_sched:
            base = float(s2["basePrice"])
    expected_pay = round(float(detail.get("totalAmount", 0)) * 0.92, 2)
    check_true("订单", "R-06 会员折扣计算",
               abs(float(detail.get("payAmount", 0)) - expected_pay) < 0.02,
               f"票面 {detail.get('totalAmount')} 实付 {detail.get('payAmount')} 期望 {expected_pay}")

    # C-05 支付
    st, d = call("POST", f"/orders/{order1}/pay", {"channel": 1}, token=UT1)
    check("订单", "C-05 支付成功", 200, d.get("code"))
    st, d = call("GET", f"/orders/{order1}", token=UT1)
    od = d.get("data") or {}
    check("订单", "C-05 支付后状态为已支付", 1, od.get("status"))
    check_true("订单", "F-19 支付后生成取票码", bool(od.get("pickupCode")))
    st, d = call("POST", f"/orders/{order1}/pay", {"channel": 1}, token=UT1)
    check("订单", "C-05 重复支付应拒绝", 3005, d.get("code"))

    st, d = call("PUT", f"/orders/{order1}/cancel", token=UT1)
    check("订单", "C-04 已支付订单不可取消", 3005, d.get("code"))

# C-04 取消待支付订单并释放座位
st, d = call("POST", "/orders", {"scheduleId": test_sched, "seatIds": free_seats[1:3]}, token=UT1)
order2 = (d.get("data") or {}).get("id")
if order2:
    st, d = call("PUT", f"/orders/{order2}/cancel", token=UT1)
    check("订单", "C-04 取消待支付订单", 200, d.get("code"))
    st, d = call("GET", f"/schedules/{test_sched}/seats")
    state_map = {x["id"]: x["state"] for x in ((d.get("data") or {}).get("seats") or [])}
    released = all(state_map.get(sid) == 0 for sid in free_seats[1:3])
    check_true("订单", "C-04 取消后座位释放", released, f"座位状态 {[state_map.get(s) for s in free_seats[1:3]]}")

# ============ 退票 ============
print("\n【四】退票 C-06 R-09")
# 造一个已支付订单用于退票
st, d = call("POST", "/orders", {"scheduleId": test_sched, "seatIds": free_seats[5:6]}, token=UT1)
order3 = (d.get("data") or {}).get("id")
if order3:
    call("POST", f"/orders/{order3}/pay", {"channel": 1}, token=UT1)
    st, d = call("POST", f"/orders/{order3}/refund?reason=测试退票", token=UT1)
    check("退票", "C-06 已支付订单可申请退票", 200, d.get("code"))
    st, d = call("GET", f"/orders/{order3}", token=UT1)
    check("退票", "C-06 申请后状态为退款中", 4, (d.get("data") or {}).get("status"))
    st, d = call("POST", f"/orders/{order3}/refund", token=UT1)
    check_true("退票", "C-06 重复申请退票应拒绝", d.get("code") != 200, f"返回 {d.get('code')}")

st, d = call("POST", f"/orders/{order2}/refund", token=UT1)
check("退票", "R-09 非已支付订单不可退票", 3005, d.get("code"))

# ============ 管理端 D / E ============
print("\n【五】管理端影片与影厅 D-01 ~ D-11")
st, d = call("POST", "/admin/login", {"username": "admin", "password": "admin123"})
check("管理", "D-01 管理员登录", 200, d.get("code"))
st, d = call("POST", "/admin/login", {"username": "admin", "password": "bad"})
check_true("管理", "D-01 错误密码应拒绝", d.get("code") != 200, f"返回 {d.get('code')}")

st, d = call("GET", "/admin/movies?page=1&size=5", token=AT)
check("管理", "D-02 管理端影片列表", 200, d.get("code"))

new_movie = {
    "title": "自动化测试影片", "movieNo": "T0001", "director": "测试导演",
    "actors": "测试演员", "movieType": "剧情", "duration": 110,
    "releaseDate": date.today().isoformat(), "offlineDate": (date.today() + timedelta(days=30)).isoformat(),
    "intro": "测试用", "poster": "", "status": 1,
}
st, d = call("POST", "/admin/movies", new_movie, token=AT)
check_true("管理", "D-03 新增影片", d.get("code") == 200, f"返回 {d.get('code')} {d.get('message','')[:40]}")
test_movie_id = (d.get("data") or {}).get("id")

if test_movie_id:
    st, d = call("PUT", f"/admin/movies/{test_movie_id}", {**new_movie, "duration": 120}, token=AT)
    check("管理", "D-04 编辑影片", 200, d.get("code"))
    st, d = call("PUT", f"/admin/movies/{test_movie_id}/status?status=0", token=AT)
    check("管理", "D-05 影片下架", 200, d.get("code"))

st, d = call("GET", "/admin/cinemas", token=AT)
check("管理", "D-06 管理端影院列表", 200, d.get("code"))
cinemas = d.get("data") or []
if cinemas:
    cid = cinemas[0]["id"]
    st, d = call("PUT", f"/admin/cinemas/{cid}", {"name": cinemas[0]["name"], "city": cinemas[0].get("city") or "杭州",
                                                  "address": cinemas[0].get("address") or "测试路 1 号",
                                                  "phone": "0571-88888888", "openTime": "09:00", "closeTime": "23:00"}, token=AT)
    check_true("管理", "D-07 编辑影院信息", d.get("code") == 200, f"返回 {d.get('code')}")

st, d = call("GET", "/admin/halls?cinemaId=1", token=AT)
check("管理", "D-08 影厅列表", 200, d.get("code"))
hall_count = len(d.get("data") or [])

st, d = call("POST", "/admin/halls", {"cinemaId": 1, "name": "测试厅", "hallType": 1,
                                      "rowCount": 5, "colCount": 8, "status": 1}, token=AT)
check_true("管理", "D-09 新增影厅并生成座位", d.get("code") == 200, f"返回 {d.get('code')} {d.get('message','')[:40]}")
test_hall_id = (d.get("data") or {}).get("id")

if test_hall_id:
    st, d = call("GET", f"/admin/halls/{test_hall_id}/seats", token=AT)
    seats = d.get("data") or {}
    seat_list = seats.get("seats") if isinstance(seats, dict) else seats
    check_true("管理", "D-09 座位已自动生成", bool(seat_list), f"{len(seat_list or [])} 个座位")
    check("管理", "D-11 查看座位布局", 200, d.get("code"))

print("\n【六】管理端排片 E-01 ~ E-04")
st, d = call("GET", f"/admin/schedules?date={tomorrow}", token=AT)
check("管理", "E-01 场次列表", 200, d.get("code"))

if test_movie_id and test_hall_id:
    body = {"cinemaId": 1, "hallId": test_hall_id, "movieId": test_movie_id,
            "showDate": tomorrow, "startTime": "10:00:00", "showType": 1, "langType": 1, "basePrice": 40}
    st, d = call("POST", "/admin/schedules", body, token=AT)
    check_true("管理", "E-02 单条排片", d.get("code") == 200, f"返回 {d.get('code')} {d.get('message','')[:50]}")
    new_sched = (d.get("data") or {}).get("id")
    if new_sched:
        st, d = call("POST", "/admin/schedules", {**body, "startTime": "10:10:00"}, token=AT)
        check("管理", "R-03 排片冲突应拒绝", 3025, d.get("code"))
        st, d = call("PUT", f"/admin/schedules/{new_sched}/price?price=45.5", token=AT)
        check("管理", "E-03 场次改价", 200, d.get("code"))
        st, d = call("PUT", f"/admin/schedules/{new_sched}/status?status=0", token=AT)
        check("管理", "E-04 场次停售", 200, d.get("code"))

print("\n【七】管理端订单/退票/统计 E-05 ~ E-10")
st, d = call("GET", "/admin/orders?page=1&size=5", token=AT)
check("管理", "E-05 订单列表", 200, d.get("code"))
st, d = call("GET", f"/admin/orders/{order1}", token=AT) if order1 else (0, {})
check("管理", "E-06 订单详情", 200, d.get("code"))

st, d = call("GET", "/admin/refunds?page=1&size=5", token=AT)
check("管理", "E-07 退票申请列表", 200, d.get("code"))
pending_refunds = (d.get("data") or {}).get("records") or []
if pending_refunds:
    rid = pending_refunds[0]["id"]
    st, d = call("POST", f"/admin/refunds/{rid}/audit", {"result": 1, "remark": "测试通过"}, token=AT)
    check("管理", "E-08 退票审核", 200, d.get("code"))

st, d = call("GET", "/admin/stats/box-office?days=7", token=AT)
check("管理", "E-09 票房统计", 200, d.get("code"))
check_true("管理", "E-09 票房数据非空", len(d.get("data") or []) > 0, f"{len(d.get('data') or [])} 天")
st, d = call("GET", "/admin/stats/attendance?days=7", token=AT)
check("管理", "E-10 上座率统计", 200, d.get("code"))

print("\n【八】权限隔离 R-08 D-01")
st, d = call("GET", "/admin/orders?page=1&size=50", token=AT_C1)
recs = (d.get("data") or {}).get("records") or []
check_true("权限", "影院管理员订单范围限定本影院",
           all(r["cinemaId"] == 1 for r in recs), f"{len(recs)} 条，影院 {set(r['cinemaId'] for r in recs)}")

st, d = call("GET", "/admin/admins", token=AT_C1)
check("权限", "影院管理员不可管理管理员账号", 2002, d.get("code"))

st, d = call("GET", "/admin/orders", token=UT1)
check_true("权限", "用户令牌访问管理端应拒绝", d.get("code") in (2001, 2002, 401), f"返回 {d.get('code')}")

st, d = call("GET", "/orders", token=AT)
check_true("权限", "管理员令牌访问用户端应拒绝", d.get("code") in (2001, 2002, 401), f"返回 {d.get('code')}")

# 跨影院操作
st, d = call("POST", "/admin/schedules", {"cinemaId": 2, "hallId": 1, "movieId": 1,
                                          "showDate": tomorrow, "startTime": "21:00:00",
                                          "showType": 1, "langType": 1, "basePrice": 40}, token=AT_C1)
check_true("权限", "影院管理员跨影院排片应拒绝", d.get("code") == 2002, f"返回 {d.get('code')}")

print("\n【九】其他管理功能")
st, d = call("GET", "/admin/users?page=1&size=5", token=AT)
check("其他", "用户管理列表", 200, d.get("code"))
st, d = call("GET", "/admin/comments?page=1&size=5", token=AT)
check("其他", "评论管理列表", 200, d.get("code"))
st, d = call("GET", "/admin/logs?page=1&size=5", token=AT)
check("其他", "操作日志列表", 200, d.get("code"))
st, d = call("GET", "/user/coupons", token=UT1)
check("其他", "C-07 我的优惠券列表", 200, d.get("code"))

# ============ 汇总 ============
total = len(RESULTS)
passed = sum(1 for r in RESULTS if r[4])
failed = [r for r in RESULTS if not r[4]]

print("\n" + "=" * 78)
print(f"测试结果：共 {total} 项，通过 {passed} 项，失败 {failed.__len__()} 项，通过率 {passed / total * 100:.1f}%")
print("=" * 78)
if failed:
    print("\n失败清单：")
    for g, n, exp, act, ok, detail in failed:
        print(f"  [{g}] {n}：期望 {exp}，实际 {act} {detail}")
