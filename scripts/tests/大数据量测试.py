# -*- coding: utf-8 -*-
"""
大数据量测试（非功能需求验证）

做法：向数据库批量写入大规模测试数据，分阶段测量核心接口的响应时间变化，
同时采集 MySQL 慢查询日志与执行计划，最后清理全部测试数据并恢复现场。

规模（默认）：
- 压测影片 1 部 + 压测影厅 1 个（600 座）+ 场次 20,000 场
- 订单 100,000 笔 + 订单明细 100,000 条 + 支付流水 100,000 条
- 操作日志 200,000 条

阶段：
  stage0  基线（现有数据）
  stage1  写入场次后（20,000 场）
  stage2  写入订单后（100,000 单）
  stage3  写入日志后（200,000 条）

运行（项目根目录）：
    python scripts/tests/大数据量测试.py
    python scripts/tests/大数据量测试.py --orders 5000 --schedules 2000 --logs 10000   # 快速验证

注意：
- 测试数据全部带标记（压测用户 13900000201、影片 PERF00000001、日志 PERF_TEST），
  脚本结束时清理并校验，不会污染演示数据；
- 慢 SQL 通过 performance_schema.events_statements_history_long 采集（可覆盖连接池中的长连接；
  MySQL 全局 long_query_time 只对新建连接生效，所以不用 slow_log）；
  测试结束会把消费者恢复为默认关闭状态；
- 服务端与脚本同机运行，结果偏保守。
"""
import argparse
import io
import json
import os
import random
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = "http://localhost:8080/api/v1"
MYSQL = r"D:\mysql\MySQL Server 8.0\bin\mysql.exe"
RESULT_DIR = os.path.join(ROOT, "docs", "00-项目状态", "性能测试数据")
RESULT_FILE = os.path.join(RESULT_DIR, "大数据量测试结果.json")

PERF_PHONE = "13900000201"
PERF_MOVIE_NO = "PERF00000001"
PERF_HALL_NO = "PERF01"
PERF_LOG_TYPE = "PERF_TEST"
PERF_SEATS = 600  # 20 行 × 30 列
SCHEDULE_PAST_RATIO = 0.6


# ------------------------------------------------------------------ 基础
def sql(statement, timeout=180):
    r = subprocess.run([MYSQL, "-u", "root", "-p123456", "--default-character-set=utf8mb4",
                        "-N", "-e", statement],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout)
    if r.returncode != 0 and r.stderr and "Warning" not in r.stderr:
        print("  [SQL 警告]", r.stderr.strip()[:160])
    return r.stdout.strip()


def api(method, path, payload=None, token=None, timeout=30):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode() or "{}")
        except Exception:
            return {"code": None, "message": f"HTTP {e.code}"}
    except Exception as e:
        return {"code": None, "message": str(e)}


def timed_get(path, token=None, timeout=60):
    t0 = time.perf_counter()
    req = urllib.request.Request(BASE + path)
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            ms = (time.perf_counter() - t0) * 1000
            try:
                code = json.loads(body.decode() or "{}").get("code")
            except Exception:
                code = None
            return code, ms, len(body)
    except urllib.error.HTTPError as e:
        body = e.read()
        ms = (time.perf_counter() - t0) * 1000
        return None, ms, len(body)
    except Exception:
        return None, (time.perf_counter() - t0) * 1000, 0


def pct(v, p):
    if not v:
        return 0
    return v[min(len(v) - 1, int(len(v) * p))]


def stats(v):
    if not v:
        return {"avg": 0, "p50": 0, "p95": 0, "max": 0}
    s = sorted(v)
    return {"avg": round(statistics.mean(s), 1), "p50": round(pct(s, 0.5), 1),
            "p95": round(pct(s, 0.95), 1), "max": round(s[-1], 1)}


def line(t):
    print("\n" + "=" * 82)
    print(t)
    print("=" * 82)


# ------------------------------------------------------------------ 数据清理
def cleanup():
    sql(f"""
USE cinema_booking;
DELETE FROM t_payment WHERE order_id IN (SELECT id FROM t_order WHERE user_id IN (SELECT id FROM t_user WHERE phone='{PERF_PHONE}'));
DELETE FROM t_order_item WHERE order_id IN (SELECT id FROM t_order WHERE user_id IN (SELECT id FROM t_user WHERE phone='{PERF_PHONE}'));
DELETE FROM t_order WHERE user_id IN (SELECT id FROM t_user WHERE phone='{PERF_PHONE}');
DELETE FROM t_user WHERE phone='{PERF_PHONE}';
DELETE FROM t_operation_log WHERE op_type='{PERF_LOG_TYPE}';
DELETE FROM t_schedule WHERE movie_id IN (SELECT id FROM t_movie WHERE movie_no='{PERF_MOVIE_NO}');
DELETE FROM t_seat WHERE hall_id IN (SELECT id FROM t_hall WHERE hall_no='{PERF_HALL_NO}');
DELETE FROM t_hall WHERE hall_no='{PERF_HALL_NO}';
DELETE FROM t_movie WHERE movie_no='{PERF_MOVIE_NO}';
UPDATE t_schedule s SET seat_sold = (SELECT COUNT(*) FROM t_order_item oi WHERE oi.schedule_id = s.id AND oi.hold_flag = 1);
""")


# ------------------------------------------------------------------ 造数
def run_sql_file(path, timeout=600):
    """把 SQL 文件导入 MySQL，返回耗时（秒）"""
    t0 = time.perf_counter()
    with open(path, "r", encoding="utf-8") as f:
        r = subprocess.run([MYSQL, "-u", "root", "-p123456", "--default-character-set=utf8mb4"],
                           stdin=f, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout)
    elapsed = time.perf_counter() - t0
    if r.returncode != 0:
        raise RuntimeError("SQL 导入失败: " + (r.stderr or "")[:500])
    return elapsed


def ensure_perf_user():
    r = api("POST", "/auth/register", {"phone": PERF_PHONE, "password": "123456", "nickname": "压测用户"})
    d = api("POST", "/auth/login", {"phone": PERF_PHONE, "password": "123456"})
    if d.get("code") != 200:
        raise RuntimeError(f"压测用户登录失败: {d}")
    uid = int(sql(f"SELECT id FROM cinema_booking.t_user WHERE phone='{PERF_PHONE}';"))
    return uid, d["data"]["token"]


def create_perf_base():
    """创建压测影片、压测影厅与 600 个座位，返回 (movie_id, hall_id, min_seat_id, max_seat_id)"""
    today = date.today()
    rel = (today - timedelta(days=60)).isoformat()
    off = (today + timedelta(days=90)).isoformat()
    sql(f"""
USE cinema_booking;
INSERT INTO t_hall (cinema_id, hall_no, name, hall_type, row_count, col_count, seat_count, status)
VALUES (1, '{PERF_HALL_NO}', '压测影厅', 1, 20, 30, {PERF_SEATS}, 1);
INSERT INTO t_movie (movie_no, title, genre, director, actors, country, language, duration,
                     release_date, offline_date, intro, poster, status)
VALUES ('{PERF_MOVIE_NO}', '压测影片', '剧情', '压测', '-', '中国', '国语', 120,
        '{rel}', '{off}', '大数据量测试专用影片', '', 1);
""")
    movie_id = int(sql(f"SELECT id FROM cinema_booking.t_movie WHERE movie_no='{PERF_MOVIE_NO}';"))
    hall_id = int(sql(f"SELECT id FROM cinema_booking.t_hall WHERE hall_no='{PERF_HALL_NO}' AND cinema_id=1;"))
    # 座位：20 行 × 30 列
    values = []
    for r in range(1, 21):
        for c in range(1, 31):
            stype = 1
            if r == 20:
                stype = 3  # 最后一排无障碍
            elif r in (19, 20):
                stype = 2
            values.append(f"({hall_id},{r},{c},{stype},1)")
    with tempfile.NamedTemporaryFile("w", suffix=".sql", delete=False, encoding="utf-8", dir=tempfile.gettempdir()) as f:
        f.write("USE cinema_booking;\n")
        f.write("INSERT INTO t_seat (hall_id,row_no,col_no,seat_type,status) VALUES\n")
        f.write(",\n".join(values) + ";\n")
        tmp = f.name
    run_sql_file(tmp)
    os.unlink(tmp)
    min_seat = int(sql(f"SELECT MIN(id) FROM cinema_booking.t_seat WHERE hall_id={hall_id};"))
    return movie_id, hall_id, min_seat


def insert_schedules(movie_id, hall_id, count):
    today = date.today()
    past_count = int(count * SCHEDULE_PAST_RATIO)
    future_count = count - past_count
    rng = random.Random(20261217)
    values = []
    i = 0
    for _ in range(past_count):
        day = (today - timedelta(days=1) - timedelta(days=(i % 60))).isoformat()
        hour = 9 + (i * 3) % 13
        start = f"{day} {hour:02d}:{(i * 7) % 60:02d}:00"
        st = datetime.strptime(start, "%Y-%m-%d %H:%M:%S")
        end = (st + timedelta(minutes=120)).strftime("%Y-%m-%d %H:%M:%S")
        values.append(
            f"('PERF{i:016d}',1,{hall_id},{movie_id},'{day}','{start}','{end}',1,1,45.00,{PERF_SEATS},{rng.randint(0, 300)},1)")
        i += 1
    for _ in range(future_count):
        day = (today + timedelta(days=1) + timedelta(days=(i % 30))).isoformat()
        hour = 9 + (i * 3) % 13
        start = f"{day} {hour:02d}:{(i * 7) % 60:02d}:00"
        st = datetime.strptime(start, "%Y-%m-%d %H:%M:%S")
        end = (st + timedelta(minutes=120)).strftime("%Y-%m-%d %H:%M:%S")
        values.append(
            f"('PERF{i:016d}',1,{hall_id},{movie_id},'{day}','{start}','{end}',1,1,45.00,{PERF_SEATS},{rng.randint(0, 300)},1)")
        i += 1
    tmp = os.path.join(tempfile.gettempdir(), "perf_schedules.sql")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("USE cinema_booking;\nSET autocommit=0; SET unique_checks=0; SET foreign_key_checks=0;\n")
        for k in range(0, len(values), 1000):
            f.write("INSERT INTO t_schedule (schedule_no,cinema_id,hall_id,movie_id,show_date,start_time,end_time,"
                    "show_type,lang_type,base_price,seat_total,seat_sold,status) VALUES\n")
            f.write(",\n".join(values[k:k + 1000]) + ";\n")
        f.write("COMMIT;\nSET unique_checks=1; SET foreign_key_checks=1;\n")
    try:
        return past_count, run_sql_file(tmp)
    finally:
        os.unlink(tmp)


def insert_orders(perf_uid, movie_id, count, min_seat):
    past = sql(f"SELECT id, show_date FROM cinema_booking.t_schedule WHERE movie_id={movie_id} ORDER BY id LIMIT {int(count)};")
    scheds = []
    for ln in past.splitlines():
        p = ln.split("\t")
        if len(p) == 2:
            scheds.append((int(p[0]), p[1]))
    # 过去场次（按插入顺序即前 SCHEDULE_PAST_RATIO 部分）
    rng = random.Random(20261218)
    start_id = int(sql("SELECT AUTO_INCREMENT FROM information_schema.tables WHERE table_schema='cinema_booking' AND table_name='t_order';"))
    random.shuffle(scheds)
    order_vals, item_vals, pay_vals = [], [], []
    for i in range(count):
        sid, day = scheds[i % len(scheds)]
        total = 35 + rng.randint(0, 65)
        pay = total
        status = 1 if rng.random() < 0.9 else 2
        hour = 8 + (i % 12)
        minute = (i * 7) % 60
        created = f"{day} {hour:02d}:{minute:02d}:00"
        pay_time = f"{day} {hour:02d}:{minute:02d}:00"
        oid = start_id + i
        order_no = f"PERF{i:016d}"
        pickup = f"9{i:07d}"
        order_vals.append(
            f"({oid},'{order_no}',{perf_uid},{sid},1,{total}.00,0.00,0.00,0.00,{pay}.00,0,1,{status},'{pickup}',"
            f"DATE_ADD('{created}',INTERVAL 15 MINUTE),'{pay_time}','{created}')")
        seat = min_seat + rng.randrange(PERF_SEATS)
        item_vals.append(f"({oid},{sid},{seat},{pay}.00,0.00,NULL,'{created}')")
        pay_vals.append(f"('PERF{i:020d}',{oid},1,{pay}.00,1,'MOCKPERF{i:020d}','{pay_time}','{created}')")

    tmp = os.path.join(tempfile.gettempdir(), "perf_orders.sql")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("USE cinema_booking;\nSET autocommit=0; SET unique_checks=0; SET foreign_key_checks=0;\n")
        for k in range(0, len(order_vals), 1000):
            f.write("INSERT INTO t_order (id,order_no,user_id,schedule_id,ticket_count,total_amount,discount_amount,"
                    "coupon_amount,points_amount,pay_amount,points_used,pay_type,status,pickup_code,expire_time,pay_time,created_at) VALUES\n")
            f.write(",\n".join(order_vals[k:k + 1000]) + ";\n")
        for k in range(0, len(item_vals), 1000):
            f.write("INSERT INTO t_order_item (order_id,schedule_id,seat_id,price,discount_share,hold_flag,created_at) VALUES\n")
            f.write(",\n".join(item_vals[k:k + 1000]) + ";\n")
        for k in range(0, len(pay_vals), 1000):
            f.write("INSERT INTO t_payment (pay_no,order_id,channel,amount,status,trade_no,pay_time,created_at) VALUES\n")
            f.write(",\n".join(pay_vals[k:k + 1000]) + ";\n")
        f.write("COMMIT;\nSET unique_checks=1; SET foreign_key_checks=1;\n")
    try:
        return start_id, run_sql_file(tmp, timeout=900)
    finally:
        os.unlink(tmp)


def insert_logs(count):
    rng = random.Random(20261219)
    now = datetime.now()
    vals = []
    for i in range(count):
        t = now - timedelta(minutes=(i % 43200))  # 近 30 天
        ts = t.strftime("%Y-%m-%d %H:%M:%S")
        vals.append(f"(1,'{PERF_LOG_TYPE}','压测','压测日志内容 {i}：用于验证大量操作日志下的分页查询性能','127.0.0.1','{ts}')")
    tmp = os.path.join(tempfile.gettempdir(), "perf_logs.sql")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("USE cinema_booking;\nSET autocommit=0; SET unique_checks=0;\n")
        for k in range(0, len(vals), 2000):
            f.write("INSERT INTO t_operation_log (admin_id,op_type,target,content,ip,created_at) VALUES\n")
            f.write(",\n".join(vals[k:k + 2000]) + ";\n")
        f.write("COMMIT;\nSET unique_checks=1;\n")
    try:
        return run_sql_file(tmp, timeout=900)
    finally:
        os.unlink(tmp)


# ------------------------------------------------------------------ 采集
def count_data(perf_uid):
    rows = sql(f"""
USE cinema_booking;
SELECT
 (SELECT COUNT(*) FROM t_order),
 (SELECT COUNT(*) FROM t_order_item),
 (SELECT COUNT(*) FROM t_payment),
 (SELECT COUNT(*) FROM t_schedule),
 (SELECT COUNT(*) FROM t_operation_log),
 (SELECT COUNT(*) FROM t_order WHERE user_id={perf_uid});
""").split("\t")
    return {
        "orders": int(rows[0]), "orderItems": int(rows[1]), "payments": int(rows[2]),
        "schedules": int(rows[3]), "operationLogs": int(rows[4]), "perfUserOrders": int(rows[5]),
    }


def table_sizes():
    # 让 InnoDB 统计信息更新，表空间数字才接近真实
    sql("USE cinema_booking; ANALYZE TABLE t_order, t_order_item, t_payment, t_schedule, t_operation_log;", timeout=120)
    out = sql("""
SELECT table_name, ROUND((data_length+index_length)/1024/1024, 2)
FROM information_schema.tables
WHERE table_schema='cinema_booking' AND table_type='BASE TABLE'
ORDER BY (data_length+index_length) DESC LIMIT 8;
""")
    res = []
    for ln in out.splitlines():
        p = ln.split("\t")
        if len(p) == 2:
            res.append({"table": p[0], "sizeMB": float(p[1])})
    total = sql("SELECT ROUND(SUM(data_length+index_length)/1024/1024, 2) FROM information_schema.tables WHERE table_schema='cinema_booking';")
    return float(total or 0), res


def slow_enable():
    """开启 performance_schema 语句历史（能采集连接池里已有长连接的 SQL），并清空历史"""
    sql("UPDATE performance_schema.setup_consumers SET ENABLED='YES' "
        "WHERE NAME IN ('events_statements_history','events_statements_history_long');"
        "TRUNCATE TABLE performance_schema.events_statements_history_long;")


def slow_collect(limit=10):
    rows = sql(f"""
SELECT REPLACE(REPLACE(SQL_TEXT,'\\n',' '),'\\t',' '), ROUND(TIMER_WAIT/1000000000,3), ROWS_EXAMINED, ROWS_SENT
FROM performance_schema.events_statements_history_long
WHERE CURRENT_SCHEMA='cinema_booking' AND TIMER_WAIT >= 50000000
  AND SQL_TEXT NOT LIKE '%performance_schema%'
ORDER BY TIMER_WAIT DESC LIMIT {limit};
""")
    res = []
    for ln in rows.splitlines():
        p = ln.split("\t")
        if len(p) >= 4:
            res.append({"sql": p[0][:300], "queryTimeMs": float(p[1]),
                        "rowsExamined": int(p[2] or 0), "rowsSent": int(p[3] or 0)})
    return res


def measure(endpoints, iterations):
    """endpoints: [(name, path, token)]，返回每接口延迟统计"""
    out = []
    for name, path, token in endpoints:
        # 预热 1 次，若过慢自动减少迭代
        code, ms, _ = timed_get(path, token)
        iters = iterations if ms < 1500 else max(3, iterations // 3)
        lat, sizes, err = [], [], 0
        if code == 200:
            lat.append(ms)
        else:
            err += 1
        for _ in range(iters - 1):
            code, ms, size = timed_get(path, token)
            if code == 200:
                lat.append(ms)
                sizes.append(size)
            else:
                err += 1
        st = stats(lat)
        avg_size = statistics.mean(sizes) if sizes else 0
        out.append({"name": name, "path": path, **st, "iterations": iters,
                    "avgBytes": round(avg_size), "errors": err})
    return out


def print_latency(items):
    print(f"{'接口':<22}{'平均ms':>9}{'P50':>9}{'P95':>9}{'最大ms':>9}{'响应体':>9}{'错误':>5}")
    for r in items:
        print(f"{r['name']:<22}{r['avg']:>9}{r['p50']:>9}{r['p95']:>9}{r['max']:>9}"
              f"{r['avgBytes']/1024:>7.1f}KB{r['errors']:>5}")


# ------------------------------------------------------------------ 主流程
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--orders", type=int, default=100000)
    parser.add_argument("--schedules", type=int, default=20000)
    parser.add_argument("--logs", type=int, default=200000)
    parser.add_argument("--iterations", type=int, default=10)
    args = parser.parse_args()

    print("大数据量测试开始")
    print(f"规模：场次 {args.schedules}，订单 {args.orders}，日志 {args.logs}")
    if api("GET", "/movies?state=showing&size=1").get("code") != 200:
        print("后端未启动，退出")
        sys.exit(1)

    cleanup()
    base_counts = {
        "orders": int(sql("SELECT COUNT(*) FROM cinema_booking.t_order;")),
        "operationLogs": int(sql("SELECT COUNT(*) FROM cinema_booking.t_operation_log;")),
        "schedules": int(sql("SELECT COUNT(*) FROM cinema_booking.t_schedule;")),
        "movies": int(sql("SELECT COUNT(*) FROM cinema_booking.t_movie;")),
    }
    admin_token = api("POST", "/admin/login", {"username": "admin", "password": "admin123"})["data"]["token"]
    perf_uid, perf_token = ensure_perf_user()
    movie_id, hall_id, min_seat = create_perf_base()
    print(f"压测基础数据：用户 {perf_uid}，影片 {movie_id}，影厅 {hall_id}")

    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    today = date.today().isoformat()
    real_windows = sql(f"USE cinema_booking; SELECT GROUP_CONCAT(s.id) FROM t_schedule s WHERE s.movie_id NOT IN (SELECT id FROM t_movie WHERE movie_no='{PERF_MOVIE_NO}') AND s.show_date='{tomorrow}';")
    real_sid = int(real_windows.split(",")[0]) if real_windows else 0

    endpoints_all = [
        ("用户-影片列表", "/movies?state=showing&size=50", None),
        ("用户-场次列表(明天)", f"/schedules?date={tomorrow}", None),
        ("用户-座位图(真实场次)", f"/schedules/{real_sid}/seats", None),
        ("用户-我的订单", "/orders?page=1&size=20", perf_token),
        ("用户-订单状态数", "/orders/counts", perf_token),
        ("管理端-订单第1页", "/admin/orders?page=1&size=10", admin_token),
        ("管理端-订单第50页", "/admin/orders?page=50&size=10", admin_token),
        ("管理端-订单按状态", "/admin/orders?status=1&page=1&size=10", admin_token),
        ("管理端-订单按手机号", "/admin/orders?phone=13900000201&page=1&size=10", admin_token),
        ("管理端-订单按日期", f"/admin/orders?startDate={(date.today() - timedelta(days=7)).isoformat()}&page=1&size=10", admin_token),
        ("管理端-排片(按日期)", f"/admin/schedules?date={tomorrow}", admin_token),
        ("管理端-排片(全部)", "/admin/schedules?cinemaId=1", admin_token),
        ("管理端-日志第1页", "/admin/logs?page=1&size=20", admin_token),
        ("管理端-日志第1000页", "/admin/logs?page=1000&size=20", admin_token),
        ("管理端-票房趋势30天", "/admin/stats/box-office?days=30", admin_token),
        ("管理端-影片排行30天", "/admin/stats/movies?days=30", admin_token),
        ("管理端-上座率30天", "/admin/stats/attendance?days=30&limit=20", admin_token),
        ("管理端-概览", "/admin/stats/overview", admin_token),
        ("管理端-券列表", "/admin/coupons?page=1&size=10", admin_token),
    ]

    result = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "environment": {"cpu": "i7-13650HX (14C/20T)", "memory": "16GB",
                        "note": "服务端、MySQL、压测脚本同机运行；响应时间包含网络往返与 JSON 序列化"},
        "scale": {"orders": args.orders, "schedules": args.schedules,
                  "operationLogs": args.logs, "perfSeats": PERF_SEATS},
        "importSeconds": {},
        "stages": [],
        "explains": [],
    }

    def run_stage(name, note=""):
        line(f"{name}{('：' + note) if note else ''}")
        slow_enable()
        latency = measure(endpoints_all, args.iterations)
        print_latency(latency)
        slow = slow_collect()
        counts = count_data(perf_uid)
        total_mb, tables = table_sizes()
        print(f"\n数据量：订单 {counts['orders']}，明细 {counts['orderItems']}，支付 {counts['payments']}，"
              f"场次 {counts['schedules']}，日志 {counts['operationLogs']}；库大小 {total_mb} MB")
        if slow:
            print("慢 SQL（≥50ms，performance_schema 采集，前 5 条）：")
            for q in slow[:5]:
                print(f"  {q['queryTimeMs']:.0f} ms 扫描 {q['rowsExamined']} 行 返回 {q['rowsSent']} 行  {q['sql'][:90]}")
        else:
            print("慢 SQL（≥50ms）：无")
        result["stages"].append({
            "name": name, "note": note, "counts": counts, "dbSizeMB": total_mb,
            "topTables": tables, "latency": latency, "slowQueries": slow,
        })

    try:
        # ---------- stage0 基线
        run_stage("stage0 基线", "现有演示数据")

        # ---------- stage1 场次 2 万
        past_count, sec = insert_schedules(movie_id, hall_id, args.schedules)
        result["importSeconds"]["schedules"] = round(sec, 1)
        print(f"\n已写入 {args.schedules} 场次，耗时 {sec:.1f}s")
        run_stage("stage1 写入场次后", f"{args.schedules} 场")

        # ---------- stage2 订单 10 万
        start_id, sec = insert_orders(perf_uid, movie_id, args.orders, min_seat)
        result["importSeconds"]["orders+items+payments"] = round(sec, 1)
        print(f"\n已写入 {args.orders} 订单 + 明细 + 支付，耗时 {sec:.1f}s（订单起始 id {start_id}）")
        run_stage("stage2 写入订单后", f"{args.orders} 单")

        # ---------- stage3 日志 20 万
        sec = insert_logs(args.logs)
        result["importSeconds"]["operationLogs"] = round(sec, 1)
        print(f"\n已写入 {args.logs} 条日志，耗时 {sec:.1f}s")
        run_stage("stage3 写入日志后", f"{args.logs} 条日志")

        # ---------- EXPLAIN
        line("EXPLAIN 执行计划（最终数据量下）")
        explain_queries = {
            "管理端订单列表（无筛选）": "EXPLAIN SELECT o.id FROM t_order o JOIN t_user u ON u.id=o.user_id JOIN t_schedule sc ON sc.id=o.schedule_id JOIN t_movie m ON m.id=sc.movie_id JOIN t_cinema c ON c.id=sc.cinema_id JOIN t_hall h ON h.id=sc.hall_id ORDER BY o.created_at DESC, o.id DESC LIMIT 10;",
            "管理端订单按手机号": "EXPLAIN SELECT o.id FROM t_order o JOIN t_user u ON u.id=o.user_id WHERE u.phone LIKE '%13900000201%' AND o.status=1 ORDER BY o.created_at DESC, o.id DESC LIMIT 10;",
            "票房视图聚合": "EXPLAIN SELECT s.show_date,c.id,c.name,m.id,m.title,COUNT(DISTINCT o.id),SUM(o.ticket_count),SUM(o.pay_amount) FROM t_order o JOIN t_schedule s ON s.id=o.schedule_id JOIN t_cinema c ON c.id=s.cinema_id JOIN t_movie m ON m.id=s.movie_id WHERE o.status IN (1,2) GROUP BY s.show_date,c.id,c.name,m.id,m.title;",
            "我的订单": "EXPLAIN SELECT * FROM t_order WHERE user_id=1 ORDER BY created_at DESC LIMIT 20;",
            "日志分页": "EXPLAIN SELECT l.id FROM t_operation_log l LEFT JOIN t_admin a ON a.id=l.admin_id ORDER BY l.id DESC LIMIT 20;",
        }
        for qname, q in explain_queries.items():
            out = sql("USE cinema_booking; " + q)
            lines = out.splitlines()
            explain = {"name": qname, "sql": q.replace("EXPLAIN ", ""), "plan": lines[1:3] if len(lines) > 1 else lines}
            result["explains"].append(explain)
            print(f"\n【{qname}】")
            for ln in lines[:4]:
                print("  ", ln[:200])
    finally:
        cleanup()
        remain_orders = int(sql("SELECT COUNT(*) FROM cinema_booking.t_order;"))
        remain_logs = int(sql("SELECT COUNT(*) FROM cinema_booking.t_operation_log;"))
        remain_schedules = int(sql("SELECT COUNT(*) FROM cinema_booking.t_schedule;"))
        remain_movies = int(sql("SELECT COUNT(*) FROM cinema_booking.t_movie;"))
        remain_perf = int(sql(f"SELECT COUNT(*) FROM cinema_booking.t_user WHERE phone='{PERF_PHONE}';"))
        # 恢复 performance_schema 消费者原状态（history_long 默认关闭）
        sql("UPDATE performance_schema.setup_consumers SET ENABLED='NO' "
            "WHERE NAME='events_statements_history_long';"
            "TRUNCATE TABLE performance_schema.events_statements_history_long;")
        print(f"\n清理结果：订单 {remain_orders}（基线 {base_counts['orders']}），日志 {remain_logs}（基线 {base_counts['operationLogs']}），"
              f"场次 {remain_schedules}（基线 {base_counts['schedules']}），影片 {remain_movies}（基线 {base_counts['movies']}），"
              f"残留压测用户 {remain_perf}（应 0）")
        result["cleanup"] = {"orders": remain_orders, "operationLogs": remain_logs,
                             "schedules": remain_schedules, "movies": remain_movies,
                             "perfUser": remain_perf, "baseline": base_counts}

    os.makedirs(RESULT_DIR, exist_ok=True)
    with open(RESULT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print("结果已保存:", RESULT_FILE)


if __name__ == "__main__":
    main()
