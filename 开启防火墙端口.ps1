<#
=============================================================================
 紫控 KrypXen Pro  ·  一键放行防火墙端口（绿色版用）
 -----------------------------------------------------------------------------
 为什么需要它？
   面板本身就是一台「C2 服务端」：手机 / 模拟器里装好的 APK 会【主动连回来】
   你这台电脑下面这 7 个端口。Windows 防火墙不放行，手机就一直「连不上」，
   面板上什么都不显示 —— 这和验证服务器 8443 是两条线，别混。

 放行的入站端口（来自 KrypXen Pro.exe.config，改端口记得同步改这里）：
   9999 主控端口（设备上线 / 命令下发，最关键）
   8888 HVNC（隐藏桌面）
   5055 投屏
   5058 截屏
   5059 文件管理
   5150 摄像头
   5000 麦克风

 用法（必须管理员）：
   右键「以管理员身份运行 PowerShell」，执行：
     powershell -NoProfile -ExecutionPolicy Bypass -File 开启防火墙端口.ps1
   不是管理员时，本脚本会自己弹 UAC 申请提权。

 想撤销：powershell -NoProfile -ExecutionPolicy Bypass -File 开启防火墙端口.ps1 -Remove
=============================================================================
#>
[CmdletBinding()]
param([switch]$Remove)

$Ports   = @(9999, 8888, 5055, 5058, 5059, 5150, 5000)
$RuleTag = 'KrypXen-'
function Say($m, $c = 'Gray') { Write-Host $m -ForegroundColor $c }

$wid = [Security.Principal.WindowsIdentity]::GetCurrent()
$isAdmin = ([Security.Principal.WindowsPrincipal]$wid).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
  Say ''
  Say '需要管理员权限，正在申请提权（会弹 UAC，点「是」）...' Yellow
  $al = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $PSCommandPath + '"'))
  if ($Remove) { $al += '-Remove' }
  Start-Process -FilePath 'powershell.exe' -ArgumentList $al -Verb RunAs -Wait
  exit 0
}

Say ''
Say '====  紫控 面板（C2）防火墙端口  ====' Cyan
$ips = @()
try {
  $ips = (Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
          Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } |
          Select-Object -ExpandProperty IPAddress)
} catch { }
Say ('  本机 IPv4 : ' + ($(if ($ips.Count) { $ips -join '  ' } else { '（没读到）' }))) DarkGray
Say ''

if ($Remove) {
  Say '模式：撤销（删除本脚本添加的全部规则）' Yellow
  $hit = @()
  try { $hit = @(Get-NetFirewallRule -DisplayName ($RuleTag + '*') -ErrorAction SilentlyContinue) } catch { }
  if ($hit.Count -eq 0) {
    Say '  [跳过] 没有任何 KrypXen 规则' DarkGray
  } else {
    foreach ($r in $hit) {
      try {
        Remove-NetFirewallRule -DisplayName $r.DisplayName -ErrorAction SilentlyContinue
        Say ('  [已删除] ' + $r.DisplayName) Green
      } catch { Say ('  [失败] ' + $r.DisplayName + ' : ' + $_.Exception.Message) Red }
    }
  }
} else {
  Say '模式：放行（全部规则）' Yellow
  # 旧规则先清掉
  try { Get-NetFirewallRule -DisplayName ($RuleTag + '*') -ErrorAction SilentlyContinue | Remove-NetFirewallRule -ErrorAction SilentlyContinue } catch { }
  # 1) 程序级: 面板目录下所有 exe, 任意协议 / 任意端口 (入站+出站)
  $dir = Split-Path -Parent $PSCommandPath
  $exes = @()
  try { $exes = @(Get-ChildItem -LiteralPath $dir -Filter *.exe -Recurse -File -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName) } catch { }
  $ei = 0
  foreach ($x in $exes) {
    $ei++
    $fn = [IO.Path]::GetFileName($x)
    foreach ($d in @('Inbound', 'Outbound')) {
      $rn = $RuleTag + 'App-' + $d + '-' + $ei
      try {
        New-NetFirewallRule -DisplayName $rn -Description ('KrypXen Pro 全端口放行 ' + $fn) -Direction $d -Action Allow -Program $x -Profile Any -Protocol Any -ErrorAction Stop | Out-Null
      } catch { Say ('  [失败] 程序放行 ' + $fn + ' ' + $d + ' : ' + $_.Exception.Message) Red }
    }
    Say ('  [OK] 程序级放行(全部端口/协议) ' + $fn) Green
  }
  # 2) 端口级: TCP + UDP, 入站 + 出站
  foreach ($p in $Ports) {
    foreach ($proto in @('TCP', 'UDP')) {
      foreach ($d in @('Inbound', 'Outbound')) {
        $rn = $RuleTag + $proto + '-' + $d + '-' + $p
        try {
          New-NetFirewallRule -DisplayName $rn -Description ('KrypXen Pro device callback ' + $proto + ' ' + $p) -Direction $d -Action Allow -Protocol $proto -LocalPort $p -Profile Any -ErrorAction Stop | Out-Null
        } catch { Say ('  [失败] ' + $proto + ' ' + $p + ' ' + $d + ' : ' + $_.Exception.Message) Red }
      }
    }
    Say ('  [OK] 端口放行 ' + $p + '  (TCP+UDP / 入站+出站)') Green
  }
  # 3) ICMPv4 (ping 测试)
  try {
    New-NetFirewallRule -DisplayName ($RuleTag + 'ICMPv4-In') -Description 'KrypXen Pro ping 测试' -Direction Inbound -Action Allow -Protocol ICMPv4 -IcmpType 8 -Profile Any -ErrorAction Stop | Out-Null
    Say '  [OK] ICMPv4 (ping) 已放行' Green
  } catch { Say ('  [失败] ICMPv4 : ' + $_.Exception.Message) DarkYellow }
  # 4) 全局兜底: 允许一切入站
  try {
    New-NetFirewallRule -DisplayName ($RuleTag + 'ALL-Allow-In') -Description 'KrypXen Pro 全局入站放行' -Direction Inbound -Action Allow -Profile Any -Protocol Any -ErrorAction Stop | Out-Null
    Say '  [OK] 全局入站放行 (任何程序/协议/端口) 已添加' Green
  } catch { Say ('  [失败] 全局入站放行: ' + $_.Exception.Message) Red }
}

Say ''
Say '---- 当前规则核对 ----' Cyan
$found = Get-NetFirewallRule -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like ($RuleTag + '*') }
if ($found) {
  $found | ForEach-Object {
    Say ('  ' + $_.DisplayName + '  ' + $_.Direction + '  Enabled=' + $_.Enabled + '  Action=' + $_.Action) DarkGray
  }
} else {
  Say '  （没有任何 KrypXen 规则）' DarkGray
}

Say ''
Say '---- 面板有没有在监听 ----' Cyan
$lis = Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object { $Ports -contains $_.LocalPort }
if ($lis) {
  $lis | Sort-Object LocalPort | ForEach-Object { Say ('  ' + $_.LocalAddress + ':' + $_.LocalPort + '  监听中') Green }
} else {
  Say '  现在没有进程在监听这些端口 —— 正常，必须先打开面板、登录进主界面，' DarkGray
  Say '  面板才会开始监听；规则放着不用管，面板一起来就生效。' DarkGray
}

Say ''
Say '=================================================================== ' Cyan
Say '  还要注意（手机在外网时）' Yellow
Say '  1) 这台电脑要有公网 IP。家庭宽带大多是内网 IP，需要在【路由器】上做端口映射：' Yellow
Say ('     外部 ' + ($Ports -join '/') + ' -> 本机内网IP 的同端口') Yellow
Say '  2) 云主机：厂商控制台的【安全组】也要放行同一组端口（本机防火墙只是第一层）' Yellow
Say '  3) 面板里构建 APK 时，「IP 地址」栏要填这个公网 IP —— 填 127.0.0.1 / 192.168.x.x 手机永远不上线' Yellow
Say '=================================================================== ' Cyan
Say ''
if (-not $env:KX_NOPAUSE) { Read-Host '按回车退出' }
