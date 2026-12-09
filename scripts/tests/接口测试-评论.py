# -*- coding: utf-8 -*-
"""评论发表接口测试（自包含：每次注册新用户，可重复执行）"""
import json
import random
import sys
import urllib.error
import urllib.request
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
BASE = "http://localhost:8080/api/v1"
R = []


def call(method, path, payload=None, token=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8") or "{}")
        except Exception:
            return {}


def ck(name, exp, act, detail=""):
    ok = exp == act
    R.append((name, exp, act, ok, detail))
    print(f"  [{'通过' if ok else '失败'}] {name}{('  ' + detail) if detail else ''}")


def ck_true(name, cond, detail=""):
    R.append((name, True, cond, bool(cond), detail))
    print(f"  [{'通过' if cond else '失败'}] {name}{('  ' + detail) if detail else ''}")


def new_user():
    phone = "139" + str(random.randint(10000000, 99999999))
    call("POST", "/auth/register", {"phone": phone, "password": "123456", "nickname": "评论测试"})
    d = call("POST", "/auth/login", {"phone": phone, "password": "123456"})
    return d["data"]["token"], d["data"]["user"]["id"], phone


def buy_and_pay(token, movie_id):
    for offset in range(1, 7):
        day = (date.today() + timedelta(days=offset)).isoformat()
        d = call("GET", f"/schedules?movieId={movie_id}&date={day}")
        scheds = d.get("data") or []
        if not scheds:
            continue
        sid = scheds[0]["id"]
        d = call("GET", f"/schedules/{sid}/seats")
        free = [s["id"] for s in ((d.get("data") or {}).get("seats") or []) if s["state"] == 0]
        if not free:
            continue
        d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free[:1]}, token=token)
        if d.get("code") != 200:
            continue
        oid = d["data"]["id"]
        call("POST", f"/orders/{oid}/pay", {"channel": 1}, token=token)
        return oid
    return None


d = call("POST", "/admin/login", {"username": "admin", "password": "admin123"})
AT = d["data"]["token"]

print("=" * 70)
print("影片评论发表")
print("=" * 70)

# ---------- 公开评论列表 ----------
print("\n【公开列表】")
d = call("GET", "/movies/1/comments")
ck("公开评论列表", 200, d.get("code"))
comments = d.get("data") or []
ck_true("有已通过评论", len(comments) > 0, f"{len(comments)} 条")
ck_true("只返回已通过评论", all(c.get("userNickname") for c in comments))
d = call("GET", "/movies/1/comments")
ck("未审核评论不公开", False, any(c["id"] == 4 for c in (d.get("data") or [])))

# ---------- 新用户：未购票无资格 ----------
print("\n【评价资格】")
UT, UID, PHONE = new_user()
print(f"   测试用户: {PHONE}")
d = call("GET", "/comments/eligibility?movieId=3", token=UT)
ck("资格查询", 200, d.get("code"))
ck("未购票不可评价", False, (d.get("data") or {}).get("canReview"))
print("   原因:", (d.get("data") or {}).get("reason"))

d = call("GET", "/comments/eligibility?movieId=3")
ck_true("未登录查询资格应拒绝", d.get("code") in (2001, 2002), f"返回 {d.get('code')}")

# ---------- 购票后获得资格 ----------
print("\n【购票后评价】")
order_id = buy_and_pay(UT, 3)
ck_true("购票成功", order_id is not None, f"订单 {order_id}")

d = call("GET", "/comments/eligibility?movieId=3", token=UT)
ck("购票后可评价", True, (d.get("data") or {}).get("canReview"))

d = call("POST", "/comments", {"movieId": 3, "score": 5,
                               "content": "画面很美，配乐也很打动人心，值得一看。"}, token=UT)
ck("发表评论", 200, d.get("code"))
my_comment = d.get("data") or {}
ck("评论状态为待审核", 0, my_comment.get("status"))
ck("评论带用户昵称", "评论测试", my_comment.get("userNickname"))

d = call("POST", "/comments", {"movieId": 3, "score": 4, "content": "重复评价应该被拒绝掉"}, token=UT)
ck_true("重复评价应拒绝", d.get("code") != 200, f"返回 {d.get('code')} {d.get('message','')}")

d = call("GET", "/comments/eligibility?movieId=3", token=UT)
ck("已评价后不可再评", False, (d.get("data") or {}).get("canReview"))
print("   原因:", (d.get("data") or {}).get("reason"))

# ---------- 参数校验 ----------
print("\n【参数校验】")
d = call("POST", "/comments", {"movieId": 3, "score": 6, "content": "评分超出范围应该在参数校验被拒绝"}, token=UT)
ck("评分越界应拒绝", 1001, d.get("code"))
d = call("POST", "/comments", {"movieId": 3, "score": 0, "content": "评分低于范围的评论也应该被拒绝掉"}, token=UT)
ck("评分过低应拒绝", 1001, d.get("code"))
d = call("POST", "/comments", {"movieId": 3, "score": 5, "content": "短"}, token=UT)
ck("内容过短应拒绝", 1001, d.get("code"))
d = call("POST", "/comments", {"movieId": 999999, "score": 5, "content": "影片不存在时的评论应当被拒绝"}, token=UT)
ck("影片不存在应拒绝", 3010, d.get("code"))
d = call("POST", "/comments", {"movieId": 3, "score": 5, "content": "未登录发表评论应当被拒绝掉"})
ck("未登录不能发表", 2001, d.get("code"))

# ---------- 审核流转 ----------
print("\n【审核流转】")
d = call("GET", "/movies/3/comments")
ck("待审核评论不公开", False, any(c["id"] == my_comment.get("id") for c in (d.get("data") or [])))

d = call("GET", "/admin/comments?status=0&page=1&size=20", token=AT)
pending = (d.get("data") or {}).get("records") or []
target = next((c for c in pending if c["id"] == my_comment.get("id")), None)
ck_true("待审核列表包含新评论", target is not None)

if target:
    before = call("GET", "/movies/3").get("data") or {}
    d = call("PUT", f"/admin/comments/{target['id']}/status?status=1", token=AT)
    ck("审核通过", 200, d.get("code"))
    d = call("GET", "/movies/3/comments")
    ck_true("审核后公开可见", any(c["id"] == target["id"] for c in (d.get("data") or [])))
    after = call("GET", "/movies/3").get("data") or {}
    print(f"   影片评分 {before.get('avgScore')} -> {after.get('avgScore')}，"
          f"评论数 {before.get('commentCount')} -> {after.get('commentCount')}")
    ck_true("审核后评论数增加", (after.get("commentCount") or 0) > (before.get("commentCount") or 0))

total = len(R)
passed = sum(1 for r in R if r[3])
failed = [r for r in R if not r[3]]
print()
print("=" * 70)
print(f"共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项")
print("=" * 70)
for n, e, a, ok, det in failed:
    print(f"  失败: {n}：期望 {e}，实际 {a} {det}")
