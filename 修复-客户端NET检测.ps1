<#
=============================================================================
 紫控客户端 · 启动兼容性修复（放宽 .NET Framework 版本要求）
=============================================================================
 症状：
   双击「紫控客户端」后弹窗 ——
   "Microsoft .NET Framework 安装程序检测到，此计算机不满足完成此操作所需的条件。
    产生阻塞的问题：此操作系统不支持 .NET Framework 4.8.1。"
   然后面板打不开。

 原因：
   KrypXen Pro.exe.config 里写死了
     <supportedRuntime version="v4.0" sku=".NETFramework,Version=v4.8.1" />
   老系统（Windows 10 1507/1607/1703/1709/1803、LTSC 2016、部分 Server 等）
   装不了 4.8.1，于是 .NET 启动器一直让装它 -> 装不上 -> 程序起不来。

 修复：
   把那个 sku 放宽成 v4.5。只要机器上有 .NET Framework 4.5 或更高（Win10 全系、
   Win8/8.1、Win7 SP1 装了 4.5+ 的都有），程序就直接跑，不再弹安装框。

 用法：
   右键本文件 -> 使用 PowerShell 运行；
   或者命令行： powershell -NoProfile -ExecutionPolicy Bypass -File 修复-客户端NET检测.ps1
   可以用 -Dir "D:\某个目录" 指定面板目录，用 -Sku v4.8 改成别的版本要求。
=============================================================================
#>
param(
  [string]$Dir = '',
  [string]$Sku = 'v4.5'
)
$ErrorActionPreference = 'Continue'
if ($env:ProgramFiles) { $PF = $env:ProgramFiles } else { $PF = 'C:\Program Files' }

Write-Host ''
Write-Host '==================================================================' -ForegroundColor Cyan
Write-Host '  紫控客户端 · .NET 版本要求修复' -ForegroundColor Cyan
Write-Host '==================================================================' -ForegroundColor Cyan

# ---- 本机 .NET 情况 ----
function Get-NetRelease {
  $v = $null
  foreach ($k in @('HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full',
                   'HKLM:\SOFTWARE\WOW6432Node\Microsoft\NET Framework Setup\NDP\v4\Full')) {
    $r = (Get-ItemProperty $k -ErrorAction SilentlyContinue).Release
    if ($r -and ($v -eq $null -or $r -gt $v)) { $v = $r }
  }
  return $v
}
$rel = Get-NetRelease
$os  = (Get-CimInstance Win32_OperatingSystem -ErrorAction SilentlyContinue)
if ($os) { Write-Host ('  操作系统 : ' + $os.Caption + '  build ' + $os.BuildNumber) }
$relName = '未安装 / 未知'
if ($rel) {
  if     ($rel -ge 533320) { $relName = '.NET Framework 4.8.1 或更高' }
  elseif ($rel -ge 528040) { $relName = '.NET Framework 4.8' }
  elseif ($rel -ge 461808) { $relName = '.NET Framework 4.7.2' }
  elseif ($rel -ge 460798) { $relName = '.NET Framework 4.7' }
  elseif ($rel -ge 394802) { $relName = '.NET Framework 4.6.2' }
  elseif ($rel -ge 394254) { $relName = '.NET Framework 4.6.1' }
  elseif ($rel -ge 393295) { $relName = '.NET Framework 4.6' }
  elseif ($rel -ge 378758) { $relName = '.NET Framework 4.5.1/4.5.2' }
  elseif ($rel -ge 378389) { $relName = '.NET Framework 4.5' }
}
Write-Host ('  已装 .NET : ' + $relName + '   (Release=' + $rel + ')')

# ---- 定位面板目录 ----
$cands = New-Object System.Collections.Generic.List[string]
if ($Dir) { $cands.Add($Dir) }
$cands.Add((Join-Path $PF '紫控客户端-45'))
$cands.Add('C:\Program Files\紫控客户端-45')
$cands.Add('C:\KrypXenPanel')
if ($PSScriptRoot) { $cands.Add($PSScriptRoot) }

$cfg = $null
foreach ($c in $cands) {
  if (-not $c) { continue }
  $p = Join-Path $c 'KrypXen Pro.exe.config'
  if (Test-Path -LiteralPath $p) { $cfg = $p; break }
}
if (-not $cfg) {
  Write-Host ''
  Write-Host '  没找到 KrypXen Pro.exe.config。' -ForegroundColor Yellow
  Write-Host '  把本脚本放到面板目录里再跑一次，或用 -Dir "面板目录" 指定。' -ForegroundColor Yellow
  Start-Sleep -Seconds 12
  exit 1
}
Write-Host ('  配置文件 : ' + $cfg)

# ---- 改 sku ----
try {
  $bak = $cfg + '.bak_netfix'
  if (-not (Test-Path -LiteralPath $bak)) { Copy-Item -LiteralPath $cfg -Destination $bak -Force }
  $t = [System.IO.File]::ReadAllText($cfg)
  $rep = '$1' + '.NETFramework,Version=' + $Sku + '$2'
  $new = [regex]::Replace($t, '(<supportedRuntime[^>]*sku=")\.NETFramework,Version=v[0-9.]+(")', $rep)
  if ($new -eq $t) {
    Write-Host ''
    Write-Host ('  已经是 ' + $Sku + '（或没有 sku），无需修改。') -ForegroundColor Green
  } else {
    [System.IO.File]::WriteAllText($cfg, $new, (New-Object System.Text.UTF8Encoding($true)))
    Write-Host ''
    Write-Host ('  已修复：supportedRuntime 的 .NET 版本要求 -> ' + $Sku) -ForegroundColor Green
    Write-Host ('  原文件已备份：' + $bak) -ForegroundColor DarkGray
  }
} catch {
  Write-Host ('  改配置失败：' + $_.Exception.Message) -ForegroundColor Red
  Write-Host '  多半是权限问题 —— 右键「以管理员身份运行」再试一次。' -ForegroundColor Yellow
  Start-Sleep -Seconds 12
  exit 2
}

Write-Host ''
Write-Host '  现在双击桌面「紫控客户端」试试。' -ForegroundColor Green
if ((-not $rel) -or ($rel -lt 378389)) {
  Write-Host '  [!] 这台机器看起来连 .NET Framework 4.5 都没装。' -ForegroundColor Yellow
  Write-Host '      请先装 .NET Framework 4.8（离线包）：' -ForegroundColor Yellow
  Write-Host '      https://go.microsoft.com/fwlink/?linkid=2088631' -ForegroundColor Yellow
}
Write-Host ''
Write-Host '  日志：%TEMP%\kxshield.log' -ForegroundColor DarkGray
Write-Host ''
Start-Sleep -Seconds 5
