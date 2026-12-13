# -*- coding: utf-8 -*-
"""清空排片并只给前 5 部影片排片（排版整齐，留出演示空间）"""
import io
import subprocess
import sys
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
MYSQL = r"D:\mysql\MySQL Server 8.0\bin\mysql.exe"
ROOT = r"D:\userfiles\desktop\数据库实践"


def sql(statement, db=True):
    cmd = [MYSQL, "-u", "root", "-p123456", "--default-character-set=utf8mb4", "-N", "-e", statement]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = r.stdout.strip()
    if r.returncode != 0:
        print("SQL 错误:", r.stderr.strip()[:200])
    return out


# 1. 影院 1 的影厅与座位数
rows = sql("SELECT id,name,seat_count FROM cinema_booking.t_hall WHERE cinema_id=1 ORDER BY id;")
halls = []
for line in rows.splitlines():
    parts = line.split("\t")
    if len(parts) >= 3:
        halls.append({"id": int(parts[0]), "name": parts[1], "seats": int(parts[2]),
                      "price": None})
print("影院1影厅:", [(h["id"], h["name"], h["seats"]) for h in halls])

# 2. 影片（按标题取 id、时长）
movies_sql = sql("SELECT id,title,duration FROM cinema_booking.t_movie ORDER BY id;")
movies = {}
for line in movies_sql.splitlines():
    parts = line.split("\t")
    if len(parts) >= 3:
        movies[parts[1]] = {"id": int(parts[0]), "duration": int(parts[2])}

PLAN = [
    ("碟中谍 8", "10:00:00", 57),
    ("欢迎来龙餐馆", "19:30:00", 57),
    ("肖申克的救赎", "10:00:00", 54),
    ("阿甘正传", "19:30:00", 54),
    ("盗梦空间", "14:30:00", 63),
]

# 每部影片分配一个厅，每天 1~2 场
lines = ["USE cinema_booking;", "SET FOREIGN_KEY_CHECKS=0;",
         "DELETE FROM t_order_item;", "DELETE FROM t_payment;", "DELETE FROM t_refund;",
         "DELETE FROM t_order;", "DELETE FROM t_schedule;", "SET FOREIGN_KEY_CHECKS=1;", ""]

total = 0
for idx, (title, start, price) in enumerate(PLAN):
    m = movies.get(title)
    if not m:
        print("缺少影片:", title)
        continue
    hall = halls[idx % len(halls)]
    end_minutes = m["duration"]
    h, mi, _ = map(int, start.split(":"))
    end_total = h * 60 + mi + end_minutes
    end = f"{end_total // 60:02d}:{end_total % 60:02d}:00"
    for offset in range(0, 7):
        day = (date.today() + timedelta(days=offset)).isoformat()
        no = "S" + day.replace("-", "") + start.replace(":", "")[:4] + f"{hall['id']:03d}"
        lines.append(
            "INSERT INTO t_schedule (schedule_no, cinema_id, hall_id, movie_id, show_date, "
            f"start_time, end_time, show_type, lang_type, base_price, seat_total, seat_sold, status) "
            f"VALUES ('{no}', 1, {hall['id']}, {m['id']}, '{day}', "
            f"'{day} {start}', '{day} {end}', 3, 1, {price}, {hall['seats']}, 0, 1);"
        )
        total += 1

sql_path = ROOT + r"\_rebuild_schedules.sql"
io.open(sql_path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("生成插排片 SQL，场次数:", total)

# 3. 执行
r = subprocess.run([MYSQL, "-u", "root", "-p123456", "--default-character-set=utf8mb4"],
                   stdin=open(sql_path, encoding="utf-8"), capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
print("执行结果:", "OK" if r.returncode == 0 else r.stderr.strip()[:300])

print("剩余场次:", sql("SELECT COUNT(*) FROM cinema_booking.t_schedule;").strip())
print("影院2场次:", sql("SELECT COUNT(*) FROM cinema_booking.t_schedule WHERE cinema_id=2;").strip())
print("各影片场次:")
print(sql("SELECT m.title, COUNT(*) FROM cinema_booking.t_schedule s JOIN cinema_booking.t_movie m "
          "ON m.id=s.movie_id GROUP BY m.title ORDER BY COUNT(*) DESC;"))
