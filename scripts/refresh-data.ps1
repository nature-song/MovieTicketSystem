#requires -Version 5.1
<#
  影院订票管理系统 - 刷新演示数据
  重新生成未来 7 天的场次、影片档期与样例订单，保留用户与管理员账号。
  演示前跑一次，避免场次全部过期。
#>
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$Root = Split-Path -Parent $PSScriptRoot
$Script = Join-Path $Root 'database\refresh_demo.sql'
$Mysql = 'D:\mysql\MySQL Server 8.0\bin\mysql.exe'

Write-Host ''
Write-Host '  正在刷新演示数据...' -ForegroundColor White

if (-not (Test-Path $Mysql)) {
    Write-Host "  找不到 MySQL 客户端：$Mysql" -ForegroundColor Yellow
    Write-Host '  请修改本脚本中的路径后重试。' -ForegroundColor Yellow
    exit 1
}
if (-not (Test-Path $Script)) {
    Write-Host "  找不到脚本：$Script" -ForegroundColor Yellow
    exit 1
}

& $Mysql --default-character-set=utf8mb4 -u root -p123456 -e "SOURCE $($Script -replace '\\','/');"
if ($LASTEXITCODE -eq 0) {
    Write-Host '  演示数据刷新完成。' -ForegroundColor Green
} else {
    Write-Host '  刷新失败，请检查数据库是否在运行。' -ForegroundColor Yellow
}
Write-Host ''
