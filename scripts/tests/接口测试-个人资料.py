# -*- coding: utf-8 -*-
"""个人资料 A-05 / A-06 / A-07 接口测试"""
import json
import sys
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
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8") or "{}")
        except Exception:
            return {}


def check(name, expected, actual, detail=""):
    ok = expected == actual
    RESULTS.append((name, expected, actual, ok, detail))
    print(f"  [{'通过' if ok else '失败'}] {name}{('  ' + detail) if detail else ''}")


def check_true(name, cond, detail=""):
    RESULTS.append((name, True, cond, bool(cond), detail))
    print(f"  [{'通过' if cond else '失败'}] {name}{('  ' + detail) if detail else ''}")


print("=" * 70)
print("个人资料接口测试")
print("=" * 70)

d = call("POST", "/auth/login", {"phone": "13800000005", "password": "123456"})
T = d["data"]["token"]
UID = d["data"]["user"]["id"]
print(f"\n测试账号: 13800000005 (id={UID})")

# ---------- A-05 ----------
print("\n【A-05】查看个人资料")
d = call("GET", "/user/profile", token=T)
check("A-05 返回成功", 200, d.get("code"))
p = d.get("data") or {}
check("A-05 手机号正确", "13800000005", p.get("phone"))
check("A-05 返回昵称字段", True, "nickname" in p)
check("A-05 不返回密码", False, "password" in p)
print("   资料:", {k: p.get(k) for k in ("nickname", "gender", "birthday", "email", "levelName", "points")})

d = call("GET", "/user/profile")
check("A-05 未登录应拒绝", 2001, d.get("code"))

# ---------- A-06 ----------
print("\n【A-06】修改个人资料")
d = call("GET", "/user/profile", token=T)
old = d["data"]
payload = {
    "nickname": "陈可欣",
    "gender": 2,
    "birthday": "1998-05-20",
    "email": "chenkexin@example.com",
    "avatar": "",
}
d = call("PUT", "/user/profile", payload, token=T)
check("A-06 修改成功", 200, d.get("code"))
p = d.get("data") or {}
check("A-06 昵称已更新", "陈可欣", p.get("nickname"))
check("A-06 性别已更新", 2, p.get("gender"))
check("A-06 生日已更新", "1998-05-20", p.get("birthday"))
check("A-06 邮箱已更新", "chenkexin@example.com", p.get("email"))

d = call("GET", "/user/profile", token=T)
check("A-06 重新查询保持修改", "陈可欣", (d.get("data") or {}).get("nickname"))

# 校验
d = call("PUT", "/user/profile", {**payload, "nickname": ""}, token=T)
check("A-06 昵称为空应拒绝", 1001, d.get("code"))

d = call("PUT", "/user/profile", {**payload, "email": "not-an-email"}, token=T)
check("A-06 邮箱格式错误应拒绝", 1001, d.get("code"))

future = (date.today() + timedelta(days=365)).isoformat()
d = call("PUT", "/user/profile", {**payload, "birthday": future}, token=T)
check_true("A-06 未来生日应拒绝", d.get("code") != 200, f"返回 {d.get('code')} {d.get('message','')}")

d = call("PUT", "/user/profile", {**payload, "gender": 9}, token=T)
check("A-06 非法性别应拒绝", 1001, d.get("code"))

d = call("PUT", "/user/profile", {**payload, "nickname": "超长" * 20}, token=T)
check("A-06 昵称超长应拒绝", 1001, d.get("code"))

d = call("PUT", "/user/profile", payload)
check("A-06 未登录应拒绝", 2001, d.get("code"))

# 清空可选字段
d = call("PUT", "/user/profile", {**payload, "gender": 0, "birthday": None, "email": ""}, token=T)
check("A-06 清空生日邮箱", 200, d.get("code"))
p = d.get("data") or {}
check("A-06 生日已清空", None, p.get("birthday"))
check("A-06 邮箱已清空", None, p.get("email"))

# ---------- A-07 ----------
print("\n【A-07】修改登录密码")
d = call("PUT", "/user/password", {"oldPassword": "wrongold", "newPassword": "newpass123"}, token=T)
check("A-07 原密码错误应拒绝", 1001, d.get("code"))
check_true("A-07 原密码错误提示明确", "原密码" in (d.get("message") or ""), d.get("message", ""))

d = call("PUT", "/user/password", {"oldPassword": "123456", "newPassword": "short"}, token=T)
check("A-07 新密码过短应拒绝", 1001, d.get("code"))

d = call("PUT", "/user/password", {"oldPassword": "123456", "newPassword": "123456"}, token=T)
check_true("A-07 新旧密码相同应拒绝", d.get("code") != 200, f"返回 {d.get('code')} {d.get('message','')}")

d = call("PUT", "/user/password", {"oldPassword": "123456", "newPassword": "newpass123"}, token=T)
check("A-07 修改密码成功", 200, d.get("code"))

d = call("POST", "/auth/login", {"phone": "13800000005", "password": "123456"})
check("A-07 旧密码已失效", 2003, d.get("code"))
d = call("POST", "/auth/login", {"phone": "13800000005", "password": "newpass123"})
check("A-07 新密码可登录", 200, d.get("code"))
T2 = (d.get("data") or {}).get("token")

d = call("PUT", "/user/password", {"oldPassword": "newpass123", "newPassword": "123456"}, token=T2)
check("A-07 改回原密码", 200, d.get("code"))

d = call("PUT", "/user/password", {"oldPassword": "123456", "newPassword": "newpass123"})
check("A-07 未登录应拒绝", 2001, d.get("code"))

# ---------- 隔离性 ----------
print("\n【隔离】不同用户互不影响")
d = call("POST", "/auth/login", {"phone": "13800000004", "password": "123456"})
T4 = d["data"]["token"]
d = call("GET", "/user/profile", token=T4)
check("隔离 其他用户手机号", "13800000004", (d.get("data") or {}).get("phone"))
d = call("GET", "/user/profile", token=T4)
check_true("隔离 修改的是本人资料",
           (d.get("data") or {}).get("nickname") != "陈可欣",
           f"昵称 {(d.get('data') or {}).get('nickname')}")

# 还原 13800000005 的昵称
call("POST", "/auth/login", {"phone": "13800000005", "password": "123456"})
d = call("POST", "/auth/login", {"phone": "13800000005", "password": "123456"})
T3 = d["data"]["token"]
call("PUT", "/user/profile", {**old, "birthday": old.get("birthday"), "email": old.get("email")}, token=T3)

total = len(RESULTS)
passed = sum(1 for r in RESULTS if r[3])
failed = [r for r in RESULTS if not r[3]]
print("\n" + "=" * 70)
print(f"共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项")
print("=" * 70)
for name, exp, act, ok, detail in failed:
    print(f"  失败: {name}：期望 {exp}，实际 {act} {detail}")
