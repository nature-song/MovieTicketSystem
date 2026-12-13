# -*- coding: utf-8 -*-
"""压测：多并发打核心接口，统计 QPS / 延迟 / 错误率 / 响应体大小"""
import json
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import date

sys.stdout.reconfigure(encoding="utf-8")
BASE = "http://localhost:8080/api/v1"


def call(path, token=None):
    req = urllib.request.Request(BASE + path)
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read()
            return r.status, len(body)
    except Exception as e:
        return None, 0


# 准备 token 与场次
login = json.loads(urllib.request.urlopen(
    urllib.request.Request(
        BASE + "/auth/login",
        data=json.dumps({"phone": "13800000001", "password": "123456"}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
).read())
TOKEN = login["data"]["token"]

from datetime import timedelta
sid = None
movie_id = None
for offset in (0, 1):
    day = (date.today() + timedelta(days=offset)).isoformat()
    sched = json.loads(urllib.request.urlopen(f"{BASE}/schedules?date={day}").read())
    rows = sched.get("data") or []
    if rows:
        sid = rows[0]["id"]
        movie_id = rows[0]["movieId"]
        break
print("压测场次:", sid, "影片 ID:", movie_id)

TARGETS = [
    ("影片列表", "/movies?state=showing&size=50", None),
    ("场次列表", f"/schedules?movieId={movie_id}&date={date.today().isoformat()}", None),
    ("座位图", f"/schedules/{sid}/seats", None),
    ("我的订单", "/orders", TOKEN),
]


def run_target(name, path, token, concurrency, duration=6.0):
    latencies = []
    sizes = []
    errors = 0
    lock = threading.Lock()
    stop = time.time() + duration

    def worker():
        nonlocal errors
        while time.time() < stop:
            t0 = time.time()
            status, size = call(path, token)
            dt = (time.time() - t0) * 1000
            with lock:
                if status is None:
                    errors += 1
                else:
                    latencies.append(dt)
                    sizes.append(size)

    threads = [threading.Thread(target=worker) for _ in range(concurrency)]
    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start
    total = len(latencies) + errors
    qps = total / elapsed
    lat_sorted = sorted(latencies)
    p50 = statistics.median(lat_sorted) if lat_sorted else 0
    p95 = lat_sorted[int(len(lat_sorted) * 0.95)] if lat_sorted else 0
    avg = statistics.mean(lat_sorted) if lat_sorted else 0
    avg_size = statistics.mean(sizes) if sizes else 0
    return {
        "name": name, "conc": concurrency, "total": total, "qps": qps,
        "p50": p50, "p95": p95, "avg": avg, "errors": errors,
        "err_rate": errors / total * 100 if total else 0,
        "avg_size": avg_size,
        "bandwidth_mbps": qps * avg_size * 8 / 1024 / 1024,
    }


print("\n并发\t接口\t\t完成请求\tQPS\t平均(ms)\tP50\tP95\t错误率\t响应体")
all_results = []
for conc in (10, 30, 60):
    for name, path, token in TARGETS:
        r = run_target(name, path, token, conc)
        all_results.append(r)
        print(f"{r['conc']}\t{r['name']:<6}\t{r['total']:<8}\t{r['qps']:.0f}\t{r['avg']:.1f}\t"
              f"{r['p50']:.1f}\t{r['p95']:.1f}\t{r['err_rate']:.1f}%\t{r['avg_size']/1024:.1f}KB")

print("\n=== 带宽估算（按峰值 QPS × 平均响应体）===")
for r in all_results:
    if r["conc"] == 60:
        print(f"  {r['name']:<6} {r['qps']:.0f} QPS × {r['avg_size']/1024:.1f} KB ≈ {r['bandwidth_mbps']:.1f} Mbps")

# 保存结果
with open(r"D:\userfiles\desktop\数据库实践\_perf_result.json", "w", encoding="utf-8") as f:
    json.dump(all_results, f, ensure_ascii=False, indent=1)
print("\n结果已保存 _perf_result.json")
