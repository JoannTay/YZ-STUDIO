# 价格页下单方式：一键切换 / 一键还原
#
#   系统模式（点下单 → 自助下单系统付款页）：
#     powershell -ExecutionPolicy Bypass -File A:\YZ-STUDIO\_tools\order-switch.ps1 system
#   WhatsApp 模式（原来的弹窗 → WhatsApp，系统不稳定时用）：
#     powershell -ExecutionPolicy Bypass -File A:\YZ-STUDIO\_tools\order-switch.ps1 whatsapp
#   完全还原成接系统之前的 price.html（删掉所有新代码）：
#     powershell -ExecutionPolicy Bypass -File A:\YZ-STUDIO\_tools\order-switch.ps1 restore
#
# 改完会问你要不要推上线（推 main = 网站更新，约 1–10 分钟生效）。
param([Parameter(Mandatory=$true)][ValidateSet('system','whatsapp','restore')][string]$Mode)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
$utf8 = New-Object System.Text.UTF8Encoding($false)

if ($Mode -eq 'restore') {
  git checkout price-before-order-system -- price.html
  if ($LASTEXITCODE -ne 0) { Write-Host '还原失败：找不到 price-before-order-system 这个备份点' -ForegroundColor Red; exit 1 }
  $msg = 'Price: restore original WhatsApp order flow (before order system)'
  $files = @('price.html')
  Write-Host 'price.html 已还原成接系统之前的版本。' -ForegroundColor Green
} else {
  $f = Join-Path $repo 'order-mode.js'
  if (-not (Test-Path $f)) { Write-Host 'order-mode.js 不存在（可能已经 restore 过），请先找 Claude 重新接上。' -ForegroundColor Red; exit 1 }
  $t = [IO.File]::ReadAllText($f, $utf8)
  $t = [regex]::Replace($t, "window\.YZ_ORDER_MODE = '[a-z]+';", "window.YZ_ORDER_MODE = '$Mode';")
  [IO.File]::WriteAllText($f, $t, $utf8)
  $msg = "Price: order mode -> $Mode"
  $files = @('order-mode.js')
  $name = if ($Mode -eq 'system') { '自助下单系统' } else { 'WhatsApp（原来的方式）' }
  Write-Host "已切换成：$name" -ForegroundColor Green
}

git --no-pager diff --stat -- $files
$ans = Read-Host '现在推上线吗？(y/n)'
if ($ans -eq 'y') {
  git add -- $files
  git commit -m $msg
  git push origin main
  Write-Host '已推送，网站约 1–10 分钟后更新（手机可能要刷新一下）。' -ForegroundColor Green
} else {
  Write-Host '只改了本地文件，还没上线。' -ForegroundColor Yellow
}
