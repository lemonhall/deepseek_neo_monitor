param(
  [switch]$WhatIf
)

$ErrorActionPreference = "Stop"

$taskName = "DeepSeekNeoMonitor"
if ($WhatIf) {
  Write-Host "[WhatIf] 将卸载定时任务：$taskName"
  exit 0
}
try {
  Unregister-ScheduledTask -TaskName $taskName -Confirm:$false | Out-Null
  Write-Host "已卸载定时任务：$taskName"
} catch {
  Write-Host "未找到定时任务或卸载失败：$taskName"
}
