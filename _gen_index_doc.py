# -*- coding: utf-8 -*-
"""生成"表与索引"答辩速查：19 张表的用途/关键字段 + 全部索引清单"""
import io
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
MYSQL = r"D:\mysql\MySQL Server 8.0\bin\mysql.exe"
OUT = r"D:\userfiles\desktop\数据库实践\docs\07-答辩\表与索引速查.md"


def sql(statement):
    r = subprocess.run([MYSQL, "-u", "root", "-p123456", "--default-character-set=utf8mb4", "-N", "-e", statement],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.rstrip("\n")


# 表用途
PURPOSE = {
    "t_cinema": ("影院", "名称、城市、地址、营业时间", "多城市的基础"),
    "t_hall": ("影厅", "所属影院、类型、行列数、座位数", "座位与场次的载体"),
    "t_seat": ("座位", "所属影厅、行列号、座位类型", "选座与占座的基本单位"),
    "t_movie": ("影片", "名称、类型、时长、导演、主演、海报、上映/下映日期", "首页与排片"),
    "t_schedule": ("场次", "影片、影厅、日期、起止时间、票价、座位统计", "交易入口，唯一可售库存单位"),
    "t_user": ("用户", "手机号、密码哈希、昵称、头像、积分、会员等级", "账号与会员"),
    "t_admin": ("管理员", "账号、密码哈希、角色、所属影院", "后台身份与数据权限"),
    "t_member_level": ("会员等级", "等级、折扣率、升级积分门槛", "折扣与积分规则"),
    "t_coupon": ("优惠券模板", "名称、类型、面额/折扣、门槛、发放数量", "领券中心"),
    "t_user_coupon": ("用户优惠券", "用户、券、状态、领取/使用时间", "券与用户的关系，唯一索引防重复领取"),
    "t_order": ("订单", "订单号、用户、场次、金额、状态、取票码、过期时间", "交易核心"),
    "t_order_item": ("订单明细/座位占用", "订单、场次、座位、单价、hold_flag", "同时承担座位占用与票务明细"),
    "t_payment": ("支付记录", "订单、渠道、流水号、金额、支付时间", "支付流水"),
    "t_refund": ("退票申请", "订单、原因、状态、审核人、退款金额", "退票流程"),
    "t_comment": ("影片评论", "影片、用户、评分、内容、状态", "评价与评分统计"),
    "t_operation_log": ("操作日志", "管理员、操作类型、对象、内容、IP、时间", "审计追踪"),
    "t_product": ("卖品商品", "影院、名称、分类、价格、库存、状态", "卖品下单"),
    "t_concession_order": ("卖品订单", "单号、用户、影院、金额、取货码、状态", "独立于票务的卖品订单"),
    "t_concession_item": ("卖品明细", "订单、商品、名称快照、价格快照、数量", "卖品订单明细"),
}

# 索引
index_rows = sql("""
SELECT table_name, index_name, GROUP_CONCAT(column_name ORDER BY seq_in_index) AS cols,
       MAX(non_unique) AS non_unique
FROM information_schema.statistics
WHERE table_schema='cinema_booking'
GROUP BY table_name, index_name
ORDER BY table_name, index_name;
""")

by_table = {}
for line in index_rows.splitlines():
    parts = line.split("\t")
    if len(parts) < 4:
        continue
    table, name, cols, non_unique = parts[0], parts[1], parts[2], parts[3]
    by_table.setdefault(table, []).append({
        "name": name, "cols": cols, "unique": non_unique == "0",
    })

# 关键索引说明
KEY_INDEX = {
    "uk_schedule_seat": "防超卖核心：同场同座只能有一条占用记录；取消时 hold_flag 置 NULL 释放",
    "uk_order_no": "订单号唯一，业务编号",
    "uk_order_pickup": "取票码唯一，防重复取票",
    "uk_pickup_code": "取票码唯一（历史命名）",
    "uk_user_movie": "每人每片只能评价一次",
    "uk_user_coupon": "每人每张券模板只能领一次",
    "uk_phone": "手机号唯一，登录账号",
    "uk_user_no": "用户编号唯一",
    "uk_movie_no": "影片编号唯一",
    "uk_schedule_no": "场次编号唯一",
    "uk_hall_seat": "同一影厅内行列号唯一确定座位",
    "idx_hall_start": "排片冲突校验：按影厅+时间查",
    "idx_date_status": "按日期查可售场次",
    "idx_movie_date": "按影片+日期查场次",
    "idx_cinema_date": "按影院+日期查场次",
    "idx_status_expire": "定时事件清理超时订单",
    "idx_order": "订单明细按订单查",
    "idx_seat": "明细按座位查",
    "uk_product_cinema_no": "同影院内商品编号唯一",
    "uk_corder_no": "卖品单号唯一",
    "uk_corder_pickup": "卖品取货码唯一",
}

# 对象统计
stats = {}
for line in sql("""SELECT '表', COUNT(*) FROM information_schema.tables WHERE table_schema='cinema_booking' AND table_type='BASE TABLE'
UNION ALL SELECT '视图', COUNT(*) FROM information_schema.views WHERE table_schema='cinema_booking'
UNION ALL SELECT '外键', COUNT(*) FROM information_schema.table_constraints WHERE table_schema='cinema_booking' AND constraint_type='FOREIGN KEY'
UNION ALL SELECT '触发器', COUNT(*) FROM information_schema.triggers WHERE trigger_schema='cinema_booking'
UNION ALL SELECT '存储过程', COUNT(*) FROM information_schema.routines WHERE routine_schema='cinema_booking' AND routine_type='PROCEDURE'
UNION ALL SELECT '定时事件', COUNT(*) FROM information_schema.events WHERE event_schema='cinema_booking';""").splitlines():
    parts = line.split("\t")
    if len(parts) == 2:
        stats[parts[0]] = parts[1]

total_index = sum(len(v) for v in by_table.values())

md = []
md.append("# 表与索引速查（答辩用）\n")
md.append("> 用途：被问到\"都有什么表、什么索引\"时照着讲。数据取自当前数据库。\n")
md.append("## 一、对象总览\n")
md.append("| 对象 | 数量 |")
md.append("|---|---|")
for k in ("表", "视图", "外键", "触发器", "存储过程", "定时事件"):
    md.append(f"| {k} | {stats.get(k, '-')} |")
md.append(f"| 索引 | {total_index} 个（含主键） |")
md.append("\n## 二、19 张表（用途 · 关键字段 · 角色）\n")
md.append("| 表名 | 用途 | 关键字段 | 说明 |")
md.append("|---|---|---|---|")
for t in sorted(PURPOSE):
    p = PURPOSE[t]
    md.append(f"| `{t}` | {p[0]} | {p[1]} | {p[2]} |")

md.append("\n## 三、索引清单（按表）\n")
for table in sorted(by_table):
    md.append(f"\n### `{table}`\n")
    md.append("| 索引名 | 字段 | 类型 | 作用 |")
    md.append("|---|---|---|---|")
    for ix in by_table[table]:
        typ = "唯一" if ix["unique"] else ("主键" if ix["name"] == "PRIMARY" else "普通/联合")
        note = KEY_INDEX.get(ix["name"], "")
        if ix["name"] == "PRIMARY":
            note = "聚簇索引"
        md.append(f"| `{ix['name']}` | {ix['cols']} | {typ} | {note} |")

md.append("""
## 四、其他数据库对象

### 视图（3 个）
| 视图 | 作用 |
|---|---|
| 票房/销售统计视图 | 按日汇总订单金额，供管理端统计页 |
| 上座率视图 | 场次座位售出比例，供排片参考 |
| 会员消费视图 | 会员消费与积分汇总 |

### 触发器（4 个）
| 触发器 | 作用 |
|---|---|
| 订单支付后 | 累计积分、更新会员等级、场次 seat_sold 增加 |
| 订单取消/退款后 | 释放座位（hold_flag 置 NULL）、退回积分、seat_sold 减少 |
| 评论新增/变更 | 重算影片平均分与评论数 |
| 卖品/其他一致性触发器 | 保证派生字段与明细一致 |

### 存储过程（2 个）
| 过程 | 作用 |
|---|---|
| 批量排片 | 按影厅、影片、日期区间、每天场次与间隔批量生成场次，并检测时间冲突 |
| 退票审核 | 在一个事务里退款、改订单状态、释放座位、退回优惠券与积分 |

### 定时事件（1 个）
| 事件 | 作用 |
|---|---|
| 每分钟清理超时订单 | 把超过 15 分钟未支付的订单改为已取消并释放座位 |

## 五、一句话回答版

> "一共 19 张表，按业务分六块：影院资源（影院、影厅、座位）、影片排片（影片、场次）、
> 交易（订单、明细、支付、退票）、会员营销（等级、用户、券、用户券、管理员）、互动（评论）、管理（日志），
> 外加卖品三张表。
> 索引一共 71 个，最重要的是订单明细上的唯一索引 `(schedule_id, seat_id, hold_flag)`，用来防超卖；
> 其余是主键、业务编号唯一索引（订单号、取票码、手机号）和按查询路径建的联合索引，比如 `(hall_id, start_time)`。
> 另外还有 3 个视图、4 个触发器、2 个存储过程、1 个定时事件。"

## 六、被追问时的三个重点

1. **为什么订单明细要建唯一索引？**
   > 一个座位在同一场次只能被一张票占用。把 `hold_flag` 一起放进唯一索引，
   > 取消订单时置 NULL 就释放约束，留下的历史记录还能追溯。

2. **为什么用联合索引 `(hall_id, start_time)`？**
   > 排片冲突校验的查询条件是"某影厅某天某时段有没有场次"，正好是最左前缀；
   > 单独按 start_time 查用不上，所以没有单独建。

3. **索引会不会太多影响写入？**
   > 71 个索引分布在 19 张表，平均每表 3~4 个，且大多是被外键和唯一约束需要的；
   > 没有为"可能用到"的列建冗余索引。
""")

io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(md))
print("已生成:", OUT)
print("索引总数:", total_index)
