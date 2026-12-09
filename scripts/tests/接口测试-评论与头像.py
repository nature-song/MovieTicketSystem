# -*- coding: utf-8 -*-
"""验证：评论免审核、头像上传、品牌更名"""
import json
import random
import sys
import urllib.error
import urllib.request
import uuid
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


def upload_avatar(token, filename, content):
    boundary = "----" + uuid.uuid4().hex
    body = b""
    body += f"--{boundary}\r\n".encode()
    body += f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode()
    body += b"Content-Type: image/png\r\n\r\n"
    body += content + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(BASE + "/user/avatar", data=body, method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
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


# 新用户
phone = "139" + str(random.randint(10000000, 99999999))
call("POST", "/auth/register", {"phone": phone, "password": "123456", "nickname": "评论测试"})
d = call("POST", "/auth/login", {"phone": phone, "password": "123456"})
UT = d["data"]["token"]

print("=" * 70)
print("评论免审核 / 头像上传 / 品牌")
print("=" * 70)

print("\n【品牌】")
d = call("GET", "/cinemas")
names = [c["name"] for c in (d.get("data") or [])]
ck("影院列表", 200, d.get("code"))
ck_true("影院已改名为欣欣影城", all("欣欣影城" in n for n in names), " / ".join(names))

print("\n【评论免审核】")
# 买票
sid = None
for offset in range(1, 7):
    day = (date.today() + timedelta(days=offset)).isoformat()
    dd = call("GET", f"/schedules?movieId=3&date={day}")
    if dd.get("data"):
        sid = dd["data"][0]["id"]
        break
seats = call("GET", f"/schedules/{sid}/seats")["data"]["seats"]
free = [s["id"] for s in seats if s["state"] == 0][:1]
d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free}, token=UT)
oid = d["data"]["id"]
call("POST", f"/orders/{oid}/pay", {"channel": 1}, token=UT)

d = call("POST", "/comments", {"movieId": 3, "score": 5,
                               "content": "刚看完，画面和配乐都很震撼，推荐。"}, token=UT)
ck("发表评论", 200, d.get("code"))
comment = d.get("data") or {}
ck("评论状态直接为已通过", 1, comment.get("status"))

d = call("GET", "/movies/3/comments")
ck_true("发表后立即公开可见",
        any(c["id"] == comment.get("id") for c in (d.get("data") or [])))

d = call("GET", "/movies/3")
ck_true("评分与评论数已更新", (d.get("data") or {}).get("commentCount", 0) >= 1,
        f"评论数 {(d.get('data') or {}).get('commentCount')}")

print("\n【头像上传】")
# 1x1 PNG
png = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000d4944415478da63f8cfc0f01f00050001ff9c5b7d8d0000000049454e44ae426082"
)
d = upload_avatar(UT, "avatar.png", png)
ck("头像上传", 200, d.get("code"))
avatar = (d.get("data") or {}).get("avatar")
ck_true("返回头像地址", bool(avatar) and avatar.startswith("/uploads/avatars/"), avatar or "")

if avatar:
    req = urllib.request.Request("http://localhost:8080" + avatar)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            ok = r.status == 200 and len(r.read()) > 0
    except Exception:
        ok = False
    ck_true("头像可访问", ok)

d = call("GET", "/user/profile", token=UT)
ck_true("资料中头像已更新", (d.get("data") or {}).get("avatar") == avatar)

# 非图片
d = upload_avatar(UT, "a.txt", b"hello")
ck_true("非图片应拒绝", d.get("code") != 200, f"返回 {d.get('code')}")

total = len(R)
passed = sum(1 for r in R if r[3])
failed = [r for r in R if not r[3]]
print()
print("=" * 70)
print(f"共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项")
print("=" * 70)
for n, e, a, ok, det in failed:
    print(f"  失败: {n}：期望 {e}，实际 {a} {det}")
