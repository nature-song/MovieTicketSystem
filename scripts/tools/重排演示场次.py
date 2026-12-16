# -*- coding: utf-8 -*-
"""
重排演示场次：清空现有排片，只给 5 部影片各排 7 天共 35 场，影院 2/3 留空。
用于演示"现场排片"。运行方式：

    python scripts/tools/重排演示场次.py

注意：会删除所有订单与场次（演示数据可重建），不会动用户、影片、影厅。
"""
import io
import os
import subprocess
import sys
import tempfile
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")

MYSQL = r"D:\mysql\MySQL Server 8.0\bin\mysql.exe"
SQL_FILE = r"D:\userfiles\desktop\数据库实践\scripts\tools\_rebuild_schedules.sql"

# 影片 → (每天开场时间, 票价)
PLAN = [
    ("碟中谍 8", "10:00:00", 57),
    ("欢迎来龙餐馆", "19:30:00", 57),
    ("肖申克的救赎", "10:00:00", 54),
    ("阿甘正传", "19:30:00", 54),
    ("盗梦空间", "14:30:00", 63),
]


def sql(statement):
    r = subprocess.run([MYSQL, "-u", "root", "-p123456", "--default-character-set=utf8mb4", "-N", "-e", statement],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("SQL 错误:", r.stderr.strip()[:200])
    return r.stdout.strip()


def main():
    halls = []
    for line in sql("SELECT id,name,seat_count FROM cinema_booking.t_hall WHERE cinema_id=1 ORDER BY id;").splitlines():
        parts = line.split("\t")
        if len(parts) >= 3:
            halls.append({"id": int(parts[0]), "name": parts[1], "seats": int(parts[2])})
    if not halls:
        print("未找到影院 1 的影厅")
        return

    movies = {}
    for line in sql("SELECT id,title,duration FROM cinema_booking.t_movie;").splitlines():
        parts = line.split("\t")
        if len(parts) >= 3:
            movies[parts[1]] = {"id": int(parts[0]), "duration": int(parts[2])}

    lines = ["USE cinema_booking;", "SET FOREIGN_KEY_CHECKS=0;",
             "DELETE FROM t_order_item;", "DELETE FROM t_payment;", "DELETE FROM t_refund;",
             "DELETE FROM t_order;", "DELETE FROM t_schedule;", "SET FOREIGN_KEY_CHECKS=1;", ""]

    total = 0
    for idx, (title, start, price) in enumerate(PLAN):
        m = movies.get(title)
        if not m:
            print("缺少影片，跳过:", title)
            continue
        hall = halls[idx % len(halls)]
        h, mi = map(int, start.split(":")[:2])
        end_total = h * 60 + mi + m["duration"]
        end = f"{end_total // 60:02d}:{end_total % 60:02d}:00"
        for offset in range(7):
            day = (date.today() + timedelta(days=offset)).isoformat()
            no = "S" + day.replace("-", "") + start.replace(":", "")[:4] + f"{hall['id']:03d}"
            lines.append(
                "INSERT INTO t_schedule (schedule_no, cinema_id, hall_id, movie_id, show_date, "
                "start_time, end_time, show_type, lang_type, base_price, seat_total, seat_sold, status) "
                f"VALUES ('{no}', 1, {hall['id']}, {m['id']}, '{day}', '{day} {start}', "
                f"'{day} {end}', 3, 1, {price}, {hall['seats']}, 0, 1);")
            total += 1

    io.open(SQL_FILE, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    r = subprocess.run([MYSQL, "-u", "root", "-p123456", "--default-character-set=utf8mb4"],
                       stdin=open(SQL_FILE, encoding="utf-8"), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print("完成" if r.returncode == 0 else r.stderr.strip()[:300])
    print("场次总数:", sql("SELECT COUNT(*) FROM cinema_booking.t_schedule;").strip())


if __name__ == "__main__":
    main()
