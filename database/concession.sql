-- 卖品系统（方案 B：独立卖品订单）
-- 追加到 cinema_booking 数据库
USE cinema_booking;

-- 商品
CREATE TABLE IF NOT EXISTS t_product (
    id         BIGINT AUTO_INCREMENT PRIMARY KEY,
    product_no CHAR(10)    NOT NULL COMMENT '商品编号',
    cinema_id  BIGINT      NOT NULL COMMENT '所属影院',
    category   VARCHAR(30) NULL COMMENT '分类',
    name       VARCHAR(50) NOT NULL COMMENT '商品名',
    price      DECIMAL(8, 2) NOT NULL COMMENT '售价',
    stock      INT         NOT NULL DEFAULT 0 COMMENT '库存',
    image      VARCHAR(255) NULL COMMENT '图片地址',
    status     TINYINT     NOT NULL DEFAULT 1 COMMENT '1 在售 0 停售',
    created_at DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_product_cinema_no (cinema_id, product_no),
    KEY idx_product_cinema (cinema_id, status)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

-- 卖品订单
CREATE TABLE IF NOT EXISTS t_concession_order (
    id           BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_no     CHAR(24) NOT NULL COMMENT '卖品单号',
    user_id      BIGINT   NOT NULL COMMENT '下单用户',
    cinema_id    BIGINT   NOT NULL COMMENT '取货影院',
    total_amount DECIMAL(10, 2) NOT NULL COMMENT '总额（服务端计算）',
    pickup_code  CHAR(8)  NULL COMMENT '取货码（支付后生成）',
    status       TINYINT  NOT NULL DEFAULT 0 COMMENT '0 待支付 1 已支付 2 已取货 3 已取消',
    pay_time     DATETIME NULL,
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_corder_no (order_no),
    UNIQUE KEY uk_corder_pickup (pickup_code),
    KEY idx_corder_user (user_id),
    KEY idx_corder_cinema (cinema_id, status)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

-- 卖品明细
CREATE TABLE IF NOT EXISTS t_concession_item (
    id           BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id     BIGINT        NOT NULL,
    product_id   BIGINT        NOT NULL,
    product_name VARCHAR(50)   NOT NULL COMMENT '下单时快照，防改名影响历史单',
    price        DECIMAL(8, 2) NOT NULL COMMENT '下单时单价快照',
    quantity     INT           NOT NULL,
    KEY idx_citem_order (order_id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

-- 种子商品（三家影院同款）
INSERT INTO t_product (product_no, cinema_id, category, name, price, stock, status)
SELECT p.no, c.id, p.category, p.name, p.price, p.stock, 1
FROM (SELECT 'P0001' AS no, '爆米花' AS category, '爆米花（中杯）' AS name, 12.00 AS price, 500 AS stock
      UNION ALL SELECT 'P0002', '饮品', '冰镇可乐（中杯）', 8.00, 500
      UNION ALL SELECT 'P0003', '套餐', '双人套餐（爆米花+2 可乐）', 25.00, 200
      UNION ALL SELECT 'P0004', '饮品', '矿泉水', 5.00, 300
      UNION ALL SELECT 'P0005', '小食', '薯条', 10.00, 200) p
         JOIN t_cinema c
WHERE NOT EXISTS (
    SELECT 1 FROM t_product x WHERE x.cinema_id = c.id AND x.product_no = p.no
);
