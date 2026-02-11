param(
  [switch]$Live
)

$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $repoRoot

if ($Live) { $env:RUN_LIVE_E2E = "1" }

python -m unittest discover -s tests -p "test_*.py" -v

