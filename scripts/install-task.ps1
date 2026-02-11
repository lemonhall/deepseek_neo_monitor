param(
  [switch]$WhatIf
)

$ErrorActionPreference = "Stop"

$taskName = "DeepSeekNeoMonitor"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$runScript = Join-Path $repoRoot "scripts\\run.ps1"

if (-not (Test-Path $runScript)) {
  throw "run script not found: $runScript"
}

$pwsh = (Get-Command pwsh -ErrorAction SilentlyContinue)?.Source
if (-not $pwsh) { $pwsh = "pwsh.exe" }

$startAt = (Get-Date).AddMinutes(1)
if ($WhatIf) {
  Write-Host "[WhatIf] 将创建定时任务：$taskName"
  Write-Host "[WhatIf] 动作：$pwsh -NoProfile -ExecutionPolicy Bypass -File `"$runScript`""
  Write-Host "[WhatIf] 触发器：每 30 分钟（首次：$($startAt.ToString('s'))）"
  exit 0
}

$action = New-ScheduledTaskAction -Execute $pwsh -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$runScript`""
$trigger = New-ScheduledTaskTrigger -Once -At $startAt `
  -RepetitionInterval (New-TimeSpan -Minutes 30) `
  -RepetitionDuration (New-TimeSpan -Days 3650)

$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

$userId = if ($env:USERDOMAIN) { "$($env:USERDOMAIN)\\$($env:USERNAME)" } else { $env:USERNAME }
$principal = New-ScheduledTaskPrincipal -UserId $userId -LogonType Interactive -RunLevel Limited

try {
  Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue | Out-Null
} catch {}

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal | Out-Null

Write-Host "已安装定时任务：$taskName（每 30 分钟，开始时间：$($startAt.ToString('s'))）"
