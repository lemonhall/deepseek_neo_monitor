# v1 Index: DeepSeek HF Model Release Monitor

## Vision

见 `docs/prd/PRD-0001-deepseek-hf-model-release-monitor.md`

## Milestones

1. **M1: 核心监控闭环**
   - DoD：
     - `python -m unittest discover -s tests -p "test_*.py" -v` 退出码 0
     - `pwsh -NoProfile -File scripts/run.ps1` 退出码 0（在无新模型的情况下）
2. **M2: E2E Gate**
   - DoD：
     - `pwsh -NoProfile -File scripts/install-task.ps1 -WhatIf` 退出码 0
     - `pwsh -NoProfile -File scripts/uninstall-task.ps1 -WhatIf` 退出码 0
     - `set RUN_LIVE_E2E=1; python -m unittest discover -s tests -p "test_*.py" -v` 退出码 0

## Plans

- `docs/plan/v1-monitor.md`

## Traceability Matrix (Req → Plan → Tests → Code)

| Req ID | Plan | Tests | Code |
|---|---|---|---|
| REQ-0001-001 | v1-monitor §1 | `tests/e2e/test_live_monitor.py` | `deepseek_neo_monitor/hf.py` |
| REQ-0001-002 | v1-monitor §2 | `tests/unit/test_parse_events.py` | `deepseek_neo_monitor/hf.py` |
| REQ-0001-003 | v1-monitor §3 | `tests/integration/test_bootstrap.py` | `deepseek_neo_monitor/hf.py` |
| REQ-0001-004 | v1-monitor §4 | `tests/integration/test_diff_detection.py` | `deepseek_neo_monitor/hf.py` |
| REQ-0001-005 | v1-monitor §5 | `tests/integration/test_head_ok.py` | `deepseek_neo_monitor/hf.py` |
| REQ-0001-006 | v1-monitor §6 | `tests/e2e/test_run_ps1.py` | `scripts/run.ps1` |
| REQ-0001-007 | v1-monitor §7 | `tests/e2e/test_task_scripts.py` | `scripts/install-task.ps1` / `scripts/uninstall-task.ps1` |

## ECN Index

- 无

## Differences (Vision vs Reality)

- 暂无（v1 目标是闭环与证据链完整）
