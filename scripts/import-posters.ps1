#requires -Version 5.1
<#
  影院订票管理系统 - 导入影片海报
  把海报图片按「影片编号」命名后放到项目根目录的 posters 文件夹，
  例如 M0001.jpg、M0003.png，双击本脚本即可自动复制到后端并写入数据库。

  支持扩展名：jpg / jpeg / png / webp
#>
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$Root = Split-Path -Parent $PSScriptRoot
$SourceDir = Join-Path $Root 'posters'
$TargetDir = Join-Path $Root 'backend\uploads\posters'
$Mysql = 'D:\mysql\MySQL Server 8.0\bin\mysql.exe'

Write-Host ''
Write-Host '  正在导入影片海报...' -ForegroundColor White
Write-Host ''

if (-not (Test-Path $Mysql)) {
    Write-Host "  找不到 MySQL 客户端：$Mysql" -ForegroundColor Yellow
    exit 1
}
if (-not (Test-Path $SourceDir)) {
    New-Item -ItemType Directory -Path $SourceDir | Out-Null
    Write-Host "  已创建文件夹：$SourceDir" -ForegroundColor Yellow
    Write-Host '  请把海报按 M0001.jpg 这样的文件名放进去后重新运行。' -ForegroundColor Yellow
    exit 0
}
New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null

$files = Get-ChildItem $SourceDir -File | Where-Object { $_.Name -match '^(M\d{4})\.(jpg|jpeg|png|webp)$' }
if ($files.Count -eq 0) {
    Write-Host '  posters 文件夹里没有符合命名规则的图片。' -ForegroundColor Yellow
    Write-Host '  命名示例：M0001.jpg、M0003.png' -ForegroundColor DarkGray
    Write-Host ''
    Write-Host '  当前缺少海报的影片：' -ForegroundColor White
    & $Mysql -u root -p123456 --default-character-set=utf8mb4 -N -e "SELECT CONCAT('    ', movie_no, '  ', title) FROM cinema_booking.t_movie WHERE poster IS NULL ORDER BY id;" 2>$null
    exit 0
}

$ok = 0
foreach ($file in $files) {
    $movieNo = $Matches[1]
    if ($file.Name -match '^(M\d{4})\.(jpg|jpeg|png|webp)$') {
        $movieNo = $Matches[1]
        $ext = $Matches[2].ToLower()
    }
    $destName = "$movieNo.$ext"
    Copy-Item $file.FullName (Join-Path $TargetDir $destName) -Force

    $sql = "UPDATE cinema_booking.t_movie SET poster='/uploads/posters/$destName' WHERE movie_no='$movieNo';"
    & $Mysql -u root -p123456 --default-character-set=utf8mb4 -e $sql 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK] $($file.Name) -> $destName" -ForegroundColor Green
        $ok++
    } else {
        Write-Host "  [失败] $($file.Name)" -ForegroundColor Yellow
    }
}

Write-Host ''
Write-Host "  完成，已导入 $ok 张海报。" -ForegroundColor Green

$missing = & $Mysql -u root -p123456 --default-character-set=utf8mb4 -N -e "SELECT CONCAT(movie_no, '  ', title) FROM cinema_booking.t_movie WHERE poster IS NULL ORDER BY id;" 2>$null
if ($missing) {
    Write-Host ''
    Write-Host '  仍未设置海报的影片（前台会显示渐变色占位）：' -ForegroundColor White
    $missing | ForEach-Object { Write-Host "    $_" -ForegroundColor DarkGray }
}
Write-Host ''
