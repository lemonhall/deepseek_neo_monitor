param(
  [string]$StatePath,
  [string]$LogPath
)

$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $repoRoot

$scriptPath = Join-Path $repoRoot "scripts\\monitor_deepseek_hf.py"

$StatePath = if ($StatePath) { $StatePath } elseif ($env:DEEPSEEK_MONITOR_STATE_PATH) { $env:DEEPSEEK_MONITOR_STATE_PATH } else { (Join-Path $repoRoot "data\\state.json") }
$LogPath = if ($LogPath) { $LogPath } elseif ($env:DEEPSEEK_MONITOR_LOG_PATH) { $env:DEEPSEEK_MONITOR_LOG_PATH } else { (Join-Path $repoRoot "data\\run.log") }

$debug = ($env:DEEPSEEK_MONITOR_DEBUG -eq "1")
if ($debug) {
  Write-Host ("DEBUG StatePath(param/env/resolved)={0}" -f $StatePath)
  Write-Host ("DEBUG LogPath(param/env/resolved)={0}" -f $LogPath)
}

$stateFilePath = (Resolve-Path -LiteralPath $StatePath -ErrorAction SilentlyContinue)
if ($stateFilePath) { $stateFilePath = $stateFilePath.Path } else { $stateFilePath = $StatePath }
$logFilePath = (Resolve-Path -LiteralPath $LogPath -ErrorAction SilentlyContinue)
if ($logFilePath) { $logFilePath = $logFilePath.Path } else { $logFilePath = $LogPath }

if ($debug) {
  Write-Host ("DEBUG stateFilePath(after resolve)={0}" -f $stateFilePath)
  Write-Host ("DEBUG logFilePath(after resolve)={0}" -f $logFilePath)
}

$stateFilePath = if ($stateFilePath) { $stateFilePath } else { (Join-Path $repoRoot "data\\state.json") }
$logFilePath = if ($logFilePath) { $logFilePath } else { (Join-Path $repoRoot "data\\run.log") }

$stateDir = if ($stateFilePath) { Split-Path -Parent $stateFilePath } else { $repoRoot }
if (-not $stateDir) { $stateDir = $repoRoot }
New-Item -ItemType Directory -Path $stateDir -Force | Out-Null

$pythonExe = (Get-Command python -ErrorAction SilentlyContinue)?.Source
if (-not $pythonExe) {
  $pyLauncher = (Get-Command py -ErrorAction SilentlyContinue)?.Source
  if ($pyLauncher) {
    $pythonExe = $pyLauncher
  }
}
if (-not $pythonExe) {
  Add-Content -Path $logFilePath -Value ("[{0}] ERROR: python not found on PATH" -f (Get-Date).ToString("s"))
  exit 1
}

$args = @($scriptPath, "--json", "--state", $stateFilePath)
if ($pythonExe -like "*\\py.exe") { $args = @("-3") + $args }

if ($debug) {
  Write-Host ("DEBUG pythonExe={0}" -f $pythonExe)
  Write-Host ("DEBUG pythonArgs={0}" -f ($args -join " | "))
}

$raw = & $pythonExe @args 2>> $logFilePath
$code = $LASTEXITCODE

if ($debug) {
  Write-Host ("DEBUG pythonExit={0}" -f $code)
  $rawText = [string]$raw
  Write-Host ("DEBUG rawLen={0}" -f $rawText.Length)
  if ($rawText.Length -gt 0) { Write-Host ("DEBUG rawHead={0}" -f ($rawText.Substring(0, [Math]::Min(200, $rawText.Length)))) }
}

try {
  $result = $raw | ConvertFrom-Json
} catch {
  Add-Content -Path $logFilePath -Value ("[{0}] JSON parse failed. Raw: {1}" -f (Get-Date).ToString("s"), $raw)
  exit 1
}

if ($code -eq 2 -and $null -ne $result.new_published_models -and $result.new_published_models.Count -gt 0) {
  $models = $result.new_published_models | ForEach-Object { $_.full_id }
  $first = $models[0]
  $more = $models.Count - 1

  $title = "DeepSeek：发现新模型发布"
  $body = if ($more -gt 0) { "$first 等 $($models.Count) 个" } else { "$first" }

  $restricted = @($result.new_published_models | Where-Object { $_.validation -and $_.validation.status -ne "ok" })
  if ($restricted.Count -gt 0) {
    $body2 = "校验：Activity Feed 出现 published；但模型页可能需要登录/受限(HTTP $($restricted[0].validation.http))."
  } else {
    $body2 = "校验：Activity Feed 出现 published + 模型页可访问(HTTP 2xx/3xx)。"
  }

  try {
    Add-Type -AssemblyName System.Windows.Forms | Out-Null
    Add-Type -AssemblyName System.Drawing | Out-Null
    $notify = New-Object System.Windows.Forms.NotifyIcon
    $notify.Icon = [System.Drawing.SystemIcons]::Information
    $notify.Visible = $true
    $notify.BalloonTipTitle = $title
    $notify.BalloonTipText = "$body`n$body2"
    $notify.ShowBalloonTip(8000)
    Start-Sleep -Seconds 9
    $notify.Dispose()
  } catch {
    Add-Content -Path $logFilePath -Value ("[{0}] notify failed: {1}" -f (Get-Date).ToString("s"), $_.Exception.Message)
  }

  Add-Content -Path $logFilePath -Value ("[{0}] NEW: {1}" -f (Get-Date).ToString("s"), ($models -join ", "))
  Write-Host $title
  Write-Host $body
  exit 0
}

if ($code -eq 0) {
  Add-Content -Path $logFilePath -Value ("[{0}] OK: no new models" -f (Get-Date).ToString("s"))
  exit 0
}

Add-Content -Path $logFilePath -Value ("[{0}] ERROR: {1}" -f (Get-Date).ToString("s"), ($result.error ?? "unknown"))
exit 1
