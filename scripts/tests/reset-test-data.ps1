#requires -Version 5.1
<#
  测试数据复位：把数据库恢复到可重复测试的基线。
  1. 执行 refresh_demo.sql（清空订单/支付/退票/评论，重建未来 7 天场次）
  2. 优惠券模板库存恢复为总量
  3. 删除测试过程中领取的额外优惠券（种子数据为前 8 条）
  4. 删除测试注册的账号（手机号以 139 开头，演示账号均为 138 开头）
#>
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$Mysql = 'D:\mysql\MySQL Server 8.0\bin\mysql.exe'
$Refresh = Join-Path $Root 'database\refresh_demo.sql'

if (-not (Test-Path $Mysql)) { Write-Host "找不到 mysql 客户端" -ForegroundColor Yellow; exit 1 }

Write-Host '  正在复位测试数据...' -ForegroundColor White
cmd /c "type `"$Refresh`" | `"$Mysql`" -u root -p123456 --default-character-set=utf8mb4" 2>$null

$sql = @"
USE cinema_booking;
DELETE FROM t_user_coupon WHERE id > 8;
-- 删除测试期间在管理端新建的券模板（种子券为 1~4），并按已领取数量重算剩余可领
DELETE FROM t_coupon WHERE id > 4;
UPDATE t_coupon c SET remain_qty = GREATEST(c.total_qty - (SELECT COUNT(*) FROM t_user_coupon uc WHERE uc.coupon_id = c.id), 0);
DELETE FROM t_user WHERE phone LIKE '139%';
DELETE FROM t_cinema WHERE id > 3 AND NOT EXISTS (SELECT 1 FROM t_schedule s WHERE s.cinema_id = t_cinema.id);
-- 卖品订单与库存复位
DELETE FROM t_concession_item;
DELETE FROM t_concession_order;
UPDATE t_product SET stock = CASE product_no WHEN 'P0001' THEN 500 WHEN 'P0002' THEN 500 WHEN 'P0003' THEN 200 WHEN 'P0004' THEN 300 WHEN 'P0005' THEN 200 ELSE stock END;
"@
$sql | & $Mysql -u root -p123456 --default-character-set=utf8mb4 2>$null

Write-Host '  复位完成' -ForegroundColor Green
Write-Host ''
