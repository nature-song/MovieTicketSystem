# -*- coding: utf-8 -*-
"""
并发测试（非功能需求验证）

覆盖两类内容：
一、性能压测：基准延迟 + 多档并发（10/30/60/100）读取压测 + 混合场景
二、并发正确性：
    1. 10 个用户同时抢同一个座位 → 只能 1 人成功，无超卖
    2. 10 个用户同时抢同两个座位 → 只能 1 单成功
    3. 10 个用户同时领 5 张券 → 恰好 5 人成功，不超发、不为负
    4. 同一订单 10 个并发支付请求 → 恰好 1 次成功，只生成 1 条支付流水，积分只加一次
    5. 10 个用户同时下单不同座位 → 全部成功

运行方式（项目根目录）：
    python scripts/tests/并发测试.py
    python scripts/tests/并发测试.py --quick     # 快速模式（更少并发档位/更短时长）

说明：
- 测试用临时账号（手机号 139000001xx）与测试券（名称以「并发测试券-」开头）会在结束时清理；
- 同时服务端与压测客户端运行在同一台机器上，CPU 共享，测得的吞吐偏保守；
- 只读压测不会修改业务数据；正确性验证产生的订单/券会在结束时按 SQL 清理并重算 seat_sold。
"""
import argparse
import io
import json
import os
import random
import statistics
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = "http://localhost:8080/api/v1"
MYSQL = r"D:\mysql\MySQL Server 8.0\bin\mysql.exe"
RESULT_DIR = os.path.join(ROOT, "docs", "00-项目状态", "性能测试数据")
RESULT_FILE = os.path.join(RESULT_DIR, "并发测试结果.json")

TEMP_PHONE_PREFIX = "139000001"
TEMP_USERS = 10
COUPON_PREFIX = "并发测试券-"


# ------------------------------------------------------------------ 基础工具
def sql(statement, db=True):
    r = subprocess.run([MYSQL, "-u", "root", "-p123456", "--default-character-set=utf8mb4",
                        "-N", "-e", statement],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip()


def api(method, path, payload=None, token=None, timeout=30):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return json.loads(body.decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode() or "{}")
        except Exception:
            return {"code": None, "message": f"HTTP {e.code}"}
    except Exception as e:
        return {"code": None, "message": str(e)}


def timed(method, path, payload=None, token=None):
    """返回 (code, 耗时ms, 响应体字节)"""
    t0 = time.perf_counter()
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            ms = (time.perf_counter() - t0) * 1000
            return json.loads(body.decode() or "{}").get("code"), ms, len(body)
    except urllib.error.HTTPError as e:
        body = e.read()
        ms = (time.perf_counter() - t0) * 1000
        try:
            code = json.loads(body.decode() or "{}").get("code")
        except Exception:
            code = None
        return code, ms, len(body)
    except Exception:
        return None, (time.perf_counter() - t0) * 1000, 0


def pct(sorted_values, p):
    if not sorted_values:
        return 0.0
    idx = min(len(sorted_values) - 1, int(len(sorted_values) * p))
    return sorted_values[idx]


def stats(values):
    if not values:
        return {"avg": 0, "p50": 0, "p95": 0, "p99": 0, "max": 0}
    v = sorted(values)
    return {
        "avg": round(statistics.mean(v), 1),
        "p50": round(pct(v, 0.50), 1),
        "p95": round(pct(v, 0.95), 1),
        "p99": round(pct(v, 0.99), 1),
        "max": round(v[-1], 1),
    }


def line(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ------------------------------------------------------------------ 准备
def cleanup():
    """清理测试账号、测试券与测试订单，重算 seat_sold"""
    sql(f"""
USE cinema_booking;
DELETE p FROM t_payment p JOIN t_order o ON o.id = p.order_id
  WHERE o.user_id IN (SELECT id FROM t_user WHERE phone LIKE '{TEMP_PHONE_PREFIX}%');
DELETE oi FROM t_order_item oi JOIN t_order o ON o.id = oi.order_id
  WHERE o.user_id IN (SELECT id FROM t_user WHERE phone LIKE '{TEMP_PHONE_PREFIX}%');
DELETE FROM t_user_coupon WHERE user_id IN (SELECT id FROM t_user WHERE phone LIKE '{TEMP_PHONE_PREFIX}%');
DELETE FROM t_order WHERE user_id IN (SELECT id FROM t_user WHERE phone LIKE '{TEMP_PHONE_PREFIX}%');
DELETE FROM t_user WHERE phone LIKE '{TEMP_PHONE_PREFIX}%';
DELETE FROM t_user_coupon WHERE coupon_id IN (SELECT id FROM t_coupon WHERE name LIKE '{COUPON_PREFIX}%');
DELETE FROM t_coupon WHERE name LIKE '{COUPON_PREFIX}%';
UPDATE t_schedule s SET seat_sold = (SELECT COUNT(*) FROM t_order_item oi WHERE oi.schedule_id = s.id AND oi.hold_flag = 1);
""")


def ensure_temp_users(n):
    """注册或登录 n 个临时用户，返回 [{id, phone, token}]"""
    users = []
    for i in range(1, n + 1):
        phone = f"{TEMP_PHONE_PREFIX}{i:02d}"
        r = api("POST", "/auth/register", {"phone": phone, "password": "123456", "nickname": f"并发测试{i}"})
        if r.get("code") != 200 and r.get("code") != 2005:
            print(f"  注册 {phone} 返回 {r.get('code')} {r.get('message','')}")
        d = api("POST", "/auth/login", {"phone": phone, "password": "123456"})
        if d.get("code") != 200:
            raise RuntimeError(f"临时用户 {phone} 登录失败: {d}")
        uid = int(sql(f"SELECT id FROM cinema_booking.t_user WHERE phone='{phone}';"))
        users.append({"id": uid, "phone": phone, "token": d["data"]["token"]})
    return users


def pick_schedule_and_seats():
    """选一个明天有最多空座的场次，返回 (scheduleId, [空闲座位 id])"""
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    rows = api("GET", f"/schedules?date={tomorrow}").get("data") or []
    if not rows:
        rows = api("GET", f"/schedules?date={date.today().isoformat()}").get("data") or []
    if not rows:
        raise RuntimeError("没有可用场次，请先运行重排演示场次脚本")
    best = None
    for sc in rows:
        seats = api("GET", f"/schedules/{sc['id']}/seats")["data"]["seats"]
        free = [s["id"] for s in seats if s["state"] == 0]
        if best is None or len(free) > len(best[1]):
            best = (sc["id"], free)
    return best


# ------------------------------------------------------------------ 一、压测
def benchmark_baseline(targets):
    line("一、基准延迟（顺序请求，每接口 20 次）")
    print(f"{'接口':<20}{'平均ms':>8}{'P50':>8}{'P95':>8}{'最大ms':>8}{'响应体':>9}  错误")
    out = []
    for name, path, token in targets:
        lat, sizes, err = [], [], 0
        for _ in range(20):
            code, ms, size = timed("GET", path, token=token)
            if code == 200:
                lat.append(ms)
                sizes.append(size)
            else:
                err += 1
        st = stats(lat)
        avg_size = statistics.mean(sizes) if sizes else 0
        print(f"{name:<20}{st['avg']:>8.1f}{st['p50']:>8.1f}{st['p95']:>8.1f}{st['max']:>8.1f}"
              f"{avg_size/1024:>7.1f}KB  {err}")
        out.append({"name": name, "path": path, **st,
                    "avgBytes": round(avg_size), "errors": err})
    return out


def run_load(name, path, token, concurrency, duration):
    lat, sizes = [], []
    errors = 0
    lock = threading.Lock()
    stop = time.time() + duration

    def worker():
        nonlocal errors
        local_lat, local_size, local_err = [], [], 0
        while time.time() < stop:
            code, ms, size = timed("GET", path, token=token)
            if code == 200:
                local_lat.append(ms)
                local_size.append(size)
            else:
                local_err += 1
        with lock:
            lat.extend(local_lat)
            sizes.extend(local_size)
            errors += local_err

    threads = [threading.Thread(target=worker) for _ in range(concurrency)]
    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start
    total = len(lat) + errors
    st = stats(lat)
    avg_size = statistics.mean(sizes) if sizes else 0
    return {
        "name": name, "concurrency": concurrency, "duration": round(elapsed, 1),
        "total": total, "qps": round(total / elapsed, 1),
        "avg": st["avg"], "p50": st["p50"], "p95": st["p95"], "p99": st["p99"], "max": st["max"],
        "errors": errors, "errorRate": round(errors / total * 100, 2) if total else 0,
        "avgBytes": round(avg_size),
        "bandwidthMbps": round(total / elapsed * avg_size * 8 / 1024 / 1024, 2),
    }


def benchmark_load(targets, levels, duration):
    line(f"二、并发压测（每档每接口 {duration:.0f} 秒）")
    print(f"{'并发':>4} {'接口':<12}{'QPS':>8}{'平均ms':>8}{'P50':>8}{'P95':>8}{'P99':>8}{'最大ms':>8}{'错误率':>8}{'带宽Mbps':>9}")
    out = []
    for conc in levels:
        for name, path, token in targets:
            r = run_load(name, path, token, conc, duration)
            out.append(r)
            print(f"{conc:>4} {name:<12}{r['qps']:>8.1f}{r['avg']:>8.1f}{r['p50']:>8.1f}{r['p95']:>8.1f}"
                  f"{r['p99']:>8.1f}{r['max']:>8.1f}{r['errorRate']:>7.1f}%{r['bandwidthMbps']:>9.1f}")
    return out


def run_mixed(requests, concurrency, duration):
    """混合场景：每个线程随机挑一个请求"""
    lat = []
    errors = 0
    lock = threading.Lock()
    stop = time.time() + duration
    counter = [0]

    def worker():
        nonlocal errors
        local_lat, local_err = [], 0
        while time.time() < stop:
            name, path, token = random.choice(requests)
            code, ms, _ = timed("GET", path, token=token)
            if code == 200:
                local_lat.append(ms)
                counter[0] += 1
            else:
                local_err += 1
        with lock:
            lat.extend(local_lat)
            errors += local_err

    threads = [threading.Thread(target=worker) for _ in range(concurrency)]
    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start
    st = stats(lat)
    total = len(lat) + errors
    return {"concurrency": concurrency, "total": total, "qps": round(total / elapsed, 1),
            **st, "errors": errors, "errorRate": round(errors / total * 100, 2) if total else 0}


# ------------------------------------------------------------------ 二、正确性
def barrier_call(users, path, payload_fn):
    """所有用户在同一时刻发起请求，返回每个用户的结果"""
    n = len(users)
    barrier = threading.Barrier(n)
    results = [None] * n

    def worker(i):
        try:
            barrier.wait(timeout=10)
        except threading.BrokenBarrierError:
            results[i] = {"code": None, "message": "barrier broken", "ms": 0}
            return
        payload = payload_fn(users[i])
        code, ms, _ = timed("POST", path, payload, token=users[i]["token"])
        results[i] = {"code": code, "ms": round(ms, 1), "user": users[i]["phone"]}

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results


def concurrency_checks(users, sid, free_seats, admin_token, results):
    line("三、并发正确性验证")
    users = users[:10]

    # ---- 1) 10 人抢 1 座
    seat1 = free_seats[0]
    r = barrier_call(users, "/orders", lambda u: {"scheduleId": sid, "seatIds": [seat1]})
    ok = [x for x in r if x["code"] == 200]
    conflict = [x for x in r if x["code"] == 3002]
    held = int(sql(f"SELECT COUNT(*) FROM cinema_booking.t_order_item WHERE schedule_id={sid} AND seat_id={seat1} AND hold_flag=1;"))
    orders = int(sql(f"SELECT COUNT(DISTINCT o.id) FROM cinema_booking.t_order o JOIN cinema_booking.t_order_item oi ON oi.order_id=o.id "
                     f"WHERE oi.schedule_id={sid} AND oi.seat_id={seat1} AND oi.hold_flag=1;"))
    passed = len(ok) == 1 and len(conflict) == 9 and held == 1 and orders == 1
    print(f"  [{'通过' if passed else '失败'}] 10 人同时抢 1 个座位：成功 {len(ok)} / 座位冲突 {len(conflict)} / 占座记录 {held}")
    results["抢1座"] = {"success": len(ok), "conflict3002": len(conflict), "heldRows": held,
                        "orders": orders, "passed": passed,
                        "otherCodes": sorted({x["code"] for x in r if x["code"] not in (200, 3002)})}

    # ---- 2) 10 人抢同 2 座
    seat_pair = free_seats[1:3]
    r = barrier_call(users, "/orders", lambda u: {"scheduleId": sid, "seatIds": seat_pair})
    ok = [x for x in r if x["code"] == 200]
    other = [x for x in r if x["code"] != 200]
    held = int(sql(f"SELECT COUNT(*) FROM cinema_booking.t_order_item WHERE schedule_id={sid} AND seat_id IN ({seat_pair[0]},{seat_pair[1]}) AND hold_flag=1;"))
    passed = len(ok) == 1 and held == 2 and len(other) == 9
    print(f"  [{'通过' if passed else '失败'}] 10 人同时抢同 2 个座位：成功 {len(ok)} / 失败 {len(other)} / 占座记录 {held}（应为 2）")
    results["抢2座"] = {"success": len(ok), "failed": len(other), "heldRows": held, "passed": passed,
                        "failCodes": sorted({x["code"] for x in other})}

    # ---- 3) 并发领券：10 人抢 5 张
    now = datetime.now()
    c = api("POST", "/admin/coupons", {
        "name": f"{COUPON_PREFIX}{now.strftime('%H%M%S')}",
        "couponType": 3, "faceValue": 1, "minAmount": 0,
        "validStart": (now - timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%S"),
        "validEnd": (now + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S"),
        "totalQty": 5, "scopeType": 0, "status": 1,
    }, admin_token)
    if c.get("code") != 200:
        print(f"  [失败] 创建测试券失败：{c}")
    else:
        coupon_id = c["data"]["id"]
        n = len(users)
        barrier = threading.Barrier(n)
        claim_results = [None] * n

        def claim_worker(i):
            try:
                barrier.wait(timeout=10)
            except threading.BrokenBarrierError:
                claim_results[i] = None
                return
            code, ms, _ = timed("POST", f"/coupons/{coupon_id}/claim", token=users[i]["token"])
            claim_results[i] = code

        threads = [threading.Thread(target=claim_worker, args=(i,)) for i in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        ok = sum(1 for x in claim_results if x == 200)
        sold_out = sum(1 for x in claim_results if x == 3007)
        claim_rows = int(sql(f"SELECT COUNT(*) FROM cinema_booking.t_user_coupon WHERE coupon_id={coupon_id};"))
        remain = int(sql(f"SELECT remain_qty FROM cinema_booking.t_coupon WHERE id={coupon_id};"))
        passed = ok == 5 and claim_rows == 5 and remain == 0
        print(f"  [{'通过' if passed else '失败'}] 10 人同时领 5 张券：成功 {ok} / 拒绝 {sold_out} / 领取记录 {claim_rows}（应为 5）/ 剩余 {remain}（应为 0）")
        results["并发领券"] = {"success": ok, "rejected": sold_out, "claimRows": claim_rows,
                              "remainQty": remain, "passed": passed,
                              "otherCodes": sorted({x for x in claim_results if x not in (200, 3007, None)})}

    # ---- 4) 同一订单 10 个并发支付
    seat_pay = free_seats[3]
    u = users[0]
    r = api("POST", "/orders", {"scheduleId": sid, "seatIds": [seat_pay]}, token=u["token"])
    if r.get("code") != 200:
        print(f"  [失败] 准备支付订单失败：{r}")
    else:
        order = r["data"]
        n = 10
        barrier = threading.Barrier(n)
        pay_results = [None] * n

        def pay_worker(i):
            try:
                barrier.wait(timeout=10)
            except threading.BrokenBarrierError:
                pay_results[i] = None
                return
            code, ms, _ = timed("POST", f"/orders/{order['id']}/pay", {"channel": 1}, token=u["token"])
            pay_results[i] = code

        threads = [threading.Thread(target=pay_worker, args=(i,)) for i in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        pay_ok = sum(1 for x in pay_results if x == 200)
        pay_invalid = sum(1 for x in pay_results if x == 3005)
        pay_rows = int(sql(f"SELECT COUNT(*) FROM cinema_booking.t_payment WHERE order_id={order['id']};"))
        status = int(sql(f"SELECT status FROM cinema_booking.t_order WHERE id={order['id']};"))
        points = int(sql(f"SELECT points FROM cinema_booking.t_user WHERE id={u['id']};"))
        expect_points = int(float(order["payAmount"]))
        passed = pay_ok == 1 and pay_invalid == 9 and pay_rows == 1 and status == 1 and points == expect_points
        print(f"  [{'通过' if passed else '失败'}] 同一订单 10 并发支付：成功 {pay_ok} / 状态拒绝 {pay_invalid} / 支付流水 {pay_rows}（应为 1）"
              f" / 订单状态 {status} / 积分 +{points}（应 +{expect_points}）")
        results["重复支付"] = {"success": pay_ok, "rejected3005": pay_invalid, "paymentRows": pay_rows,
                              "orderStatus": status, "points": points, "expectPoints": expect_points,
                              "passed": passed,
                              "otherCodes": sorted({x for x in pay_results if x not in (200, 3005, None)})}

    # ---- 5) 10 人并发下单不同座位
    seats = free_seats[5:15]
    if len(seats) >= 10:
        barrier = threading.Barrier(10)
        order_results = [None] * 10

        def order_worker(i):
            try:
                barrier.wait(timeout=10)
            except threading.BrokenBarrierError:
                order_results[i] = None
                return
            code, ms, _ = timed("POST", "/orders",
                                {"scheduleId": sid, "seatIds": [seats[i]]}, token=users[i]["token"])
            order_results[i] = code

        start = time.time()
        threads = [threading.Thread(target=order_worker, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        elapsed = time.time() - start
        ok = sum(1 for x in order_results if x == 200)
        passed = ok == 10
        print(f"  [{'通过' if passed else '失败'}] 10 人同时下单不同座位：成功 {ok}/10，耗时 {elapsed*1000:.0f} ms")
        results["并发下单"] = {"success": ok, "elapsedMs": round(elapsed * 1000), "passed": passed,
                              "otherCodes": sorted({x for x in order_results if x not in (200, None)})}


# ------------------------------------------------------------------ 主流程
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="快速模式：并发档位更少、时长更短")
    parser.add_argument("--duration", type=float, default=None)
    args = parser.parse_args()

    levels = [10, 30] if args.quick else [10, 30, 60, 100]
    duration = args.duration if args.duration else (3.0 if args.quick else 5.0)

    line("并发测试开始")
    print("服务连通性:", api("GET", "/movies?state=showing&size=1").get("code"))
    if api("GET", "/movies?state=showing&size=1").get("code") != 200:
        print("后端未启动，退出")
        sys.exit(1)

    cleanup()

    admin_token = api("POST", "/admin/login", {"username": "admin", "password": "admin123"})["data"]["token"]
    demo_token = api("POST", "/auth/login", {"phone": "13800000001", "password": "123456"})["data"]["token"]
    sid, free_seats = pick_schedule_and_seats()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    print(f"测试场次: {sid}，空闲座位 {len(free_seats)} 个")

    targets = [
        ("影片列表", "/movies?state=showing&size=50", None),
        ("场次列表", f"/schedules?date={tomorrow}", None),
        ("座位图", f"/schedules/{sid}/seats", None),
        ("我的订单", "/orders?page=1&size=20", demo_token),
    ]
    baseline_targets = targets + [
        ("影片详情", "/movies/3", None),
        ("管理端订单", "/admin/orders?page=1&size=10", admin_token),
        ("票房统计", "/admin/stats/box-office?days=7", admin_token),
        ("管理端日志", "/admin/logs?page=1&size=20", admin_token),
    ]

    result = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "environment": {"cpu": "i7-13650HX (14C/20T)", "memory": "16GB",
                        "note": "服务端与压测客户端同机运行，结果偏保守"},
        "scheduleId": sid, "freeSeats": len(free_seats),
        "levels": levels, "durationSec": duration,
    }

    result["baseline"] = benchmark_baseline(baseline_targets)

    result["load"] = benchmark_load(targets, levels, duration)

    line(f"三、混合场景（{levels[-1]} 并发，随机混合四个接口，{duration:.0f} 秒）")
    mixed = run_mixed(targets, levels[-1], duration)
    print(f"  QPS {mixed['qps']}，平均 {mixed['avg']} ms，P95 {mixed['p95']} ms，错误率 {mixed['errorRate']}%")
    result["mixed"] = mixed

    users = ensure_temp_users(TEMP_USERS)
    result["concurrency"] = {}
    try:
        concurrency_checks(users, sid, free_seats, admin_token, result["concurrency"])
    finally:
        cleanup()
        remain_orders = int(sql("SELECT COUNT(*) FROM cinema_booking.t_order;"))
        remain_users = int(sql(f"SELECT COUNT(*) FROM cinema_booking.t_user WHERE phone LIKE '{TEMP_PHONE_PREFIX}%';"))
        remain_coupons = int(sql(f"SELECT COUNT(*) FROM cinema_booking.t_coupon WHERE name LIKE '{COUPON_PREFIX}%';"))
        print(f"\n清理结果：残留测试订单 {remain_orders} 条（原有 0），残留测试用户 {remain_users} 个，残留测试券 {remain_coupons} 张")

    os.makedirs(RESULT_DIR, exist_ok=True)
    with open(RESULT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print("结果已保存:", RESULT_FILE)

    # 汇总判定
    line("判定汇总")
    all_ok = all(v.get("passed") for v in result["concurrency"].values())
    load_errors = sum(r["errors"] for r in result["load"])
    print(f"并发正确性: {'全部通过' if all_ok else '存在失败'}  |  压测错误总数: {load_errors}")
    for k, v in result["concurrency"].items():
        print(f"  {k}: {'通过' if v.get('passed') else '失败'}")


if __name__ == "__main__":
    main()
