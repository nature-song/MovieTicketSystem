#requires -Version 5.1
<#
  影院订票管理系统 - 停止服务
  关闭占用 8080 与 5173 端口的进程，数据库服务保持运行。
#>
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Stop-Port($port, $name) {
    $conn = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if (-not $conn) {
        Write-Host "  $name 未在运行" -ForegroundColor DarkGray
        return
    }
    $pids = $conn | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($procId in $pids) {
        try {
            Stop-Process -Id $procId -Force -ErrorAction Stop
            Write-Host "  已停止 $name（PID $procId）" -ForegroundColor Green
        } catch {
            Write-Host "  停止 $name 失败：$($_.Exception.Message)" -ForegroundColor Yellow
        }
    }
}

Write-Host ''
Write-Host '  正在停止影院订票管理系统...' -ForegroundColor White
Stop-Port 8080 '后端服务'
Stop-Port 5173 '前端服务'
Write-Host ''
Write-Host '  完成。数据库服务保持运行，无需关闭。' -ForegroundColor White
Write-Host ''
