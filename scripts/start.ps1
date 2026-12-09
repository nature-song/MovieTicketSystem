#requires -Version 5.1
<#
  影院订票管理系统 - 一键启动
  依次检查：MySQL 服务 -> 后端 8080 -> 前端 5173 -> 打开浏览器
  已在运行的服务会跳过，不会重复启动。
#>
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'Continue'

$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root 'backend'
$Frontend = Join-Path $Root 'frontend'
$Jar = Join-Path $Backend 'target\cinema-booking-0.0.1-SNAPSHOT.jar'

function Write-Step($text) { Write-Host "==> $text" -ForegroundColor Cyan }
function Write-Ok($text) { Write-Host "    [OK] $text" -ForegroundColor Green }
function Write-Warn($text) { Write-Host "    [注意] $text" -ForegroundColor Yellow }

function Test-Port($port) {
    $conn = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    return [bool]$conn
}

<#
  选择 Java：依次尝试 JAVA_HOME、已知 JDK 17 路径、PATH 中的 java。
  必须校验主版本 >= 17，否则会误用系统里的 Java 8，
  导致 UnsupportedClassVersionError（jar 是 Java 17 编译的）。
#>
function Resolve-Java {
    $candidates = @()
    if ($env:JAVA_HOME) { $candidates += (Join-Path $env:JAVA_HOME 'bin\java.exe') }
    $candidates += 'D:\Java\jdk-17.0.2\bin\java.exe'
    $cmd = Get-Command java -ErrorAction SilentlyContinue
    if ($cmd) { $candidates += $cmd.Source }

    foreach ($candidate in $candidates) {
        if (-not $candidate -or -not (Test-Path $candidate)) { continue }
        try {
            $line = & $candidate -version 2>&1 | Select-Object -First 1
            if ("$line" -match 'version "(\d+)') {
                if ([int]$Matches[1] -ge 17) { return $candidate }
            }
        } catch {
            continue
        }
    }
    return $null
}

Write-Host ''
Write-Host '  ============================================' -ForegroundColor White
Write-Host '        影院订票管理系统 - 启动中' -ForegroundColor White
Write-Host '  ============================================' -ForegroundColor White
Write-Host ''

# ---------- 1. MySQL ----------
Write-Step '检查数据库服务 MySQL80'
$mysql = Get-Service MySQL80 -ErrorAction SilentlyContinue
if ($null -eq $mysql) {
    Write-Warn '未找到 MySQL80 服务，请确认 MySQL 已安装'
} elseif ($mysql.Status -eq 'Running') {
    Write-Ok '数据库已在运行'
} else {
    Write-Host '    正在启动数据库服务...'
    try {
        Start-Service MySQL80 -ErrorAction Stop
        Start-Sleep -Seconds 3
        Write-Ok '数据库已启动'
    } catch {
        Write-Warn '数据库启动失败，可能需要管理员权限。请右键选择「以管理员身份运行」'
    }
}

# ---------- 2. 后端 ----------
Write-Step '检查后端服务（8080）'
if (Test-Port 8080) {
    Write-Ok '后端已在运行'
} else {
    $java = Resolve-Java
    if (-not $java) {
        Write-Warn '找不到 JDK 17。请安装后重试，或把 JAVA_HOME 指向 JDK 17 目录'
    } else {
        Write-Host "    使用 Java：$java"
        $env:JAVA_HOME = Split-Path -Parent (Split-Path -Parent $java)

        if (-not (Test-Path $Jar)) {
            Write-Host '    首次运行，正在编译后端，大约需要 1-2 分钟...'
            Push-Location $Backend
            & "$Backend\mvnw.cmd" -B -q package -DskipTests 2>&1 | Out-Null
            Pop-Location
        }

        if (Test-Path $Jar) {
            $log = Join-Path $Backend '_run.log'
            Start-Process -FilePath $java `
                -ArgumentList @('-jar', $Jar) `
                -WorkingDirectory $Backend `
                -RedirectStandardOutput $log `
                -RedirectStandardError "$log.err" `
                -WindowStyle Hidden
            Write-Host '    正在启动后端...'
            $ready = $false
            for ($i = 0; $i -lt 40; $i++) {
                Start-Sleep -Seconds 2
                if (Test-Port 8080) { $ready = $true; break }
            }
            if ($ready) { Write-Ok '后端已就绪' }
            else { Write-Warn "后端启动超时，请查看日志：$log" }
        } else {
            Write-Warn '后端编译失败，请手动执行 mvnw package 查看错误'
        }
    }
}

# ---------- 3. 前端 ----------
Write-Step '检查前端服务（5173）'
if (Test-Port 5173) {
    Write-Ok '前端已在运行'
} else {
    $npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
    if (-not $npm) { $npm = Get-Command npm -ErrorAction SilentlyContinue }
    if (-not $npm) {
        Write-Warn '找不到 npm，请确认已安装 Node.js'
    } else {
        $log = Join-Path $Frontend '_vite.log'
        Start-Process -FilePath 'cmd.exe' `
            -ArgumentList '/c', "npm run dev > `"$log`" 2>&1" `
            -WorkingDirectory $Frontend `
            -WindowStyle Hidden
        Write-Host '    正在启动前端...'
        $ready = $false
        for ($i = 0; $i -lt 30; $i++) {
            Start-Sleep -Seconds 2
            if (Test-Port 5173) { $ready = $true; break }
        }
        if ($ready) { Write-Ok '前端已就绪' }
        else { Write-Warn "前端启动超时，请查看日志：$log" }
    }
}

# ---------- 4. 打开浏览器 ----------
Write-Host ''
if ((Test-Port 5173) -and (Test-Port 8080)) {
    Write-Host '  启动完成，正在打开浏览器...' -ForegroundColor Green
    Start-Sleep -Seconds 1
    Start-Process 'http://127.0.0.1:5173'
    Write-Host ''
    Write-Host '  观众端：  http://127.0.0.1:5173' -ForegroundColor White
    Write-Host '  管理端：  http://127.0.0.1:5173/admin/login' -ForegroundColor White
    Write-Host '  接口文档：http://127.0.0.1:8080/swagger-ui.html' -ForegroundColor White
    Write-Host ''
    Write-Host '  演示账号：13800000001 / 123456        管理员：admin / admin123' -ForegroundColor DarkGray
} else {
    Write-Host '  有服务未能启动，请根据上面的提示排查。' -ForegroundColor Yellow
}
Write-Host ''
