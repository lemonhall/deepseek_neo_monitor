# v1: Monitoring + State + Notification + Schedule

## Goal

完成 REQ-0001-001..007 的可验证闭环：抓取 → 解析 → 基线 → 差异检测 → 反假消息校验 → 提醒 → 计划任务。

## PRD Trace

- REQ-0001-001
- REQ-0001-002
- REQ-0001-003
- REQ-0001-004
- REQ-0001-005
- REQ-0001-006
- REQ-0001-007

## Acceptance

- 全量测试：`python -m unittest discover -s tests -p "test_*.py" -v`
- Live E2E：`$env:RUN_LIVE_E2E='1'; python -m unittest discover -s tests -p "test_*.py" -v`
- 人工入口：`pwsh -NoProfile -File scripts/run.ps1`

## Files

- `deepseek_neo_monitor/hf.py`
- `scripts/monitor_deepseek_hf.py`
- `scripts/run.ps1`
- `scripts/install-task.ps1`
- `scripts/uninstall-task.ps1`
- `tests/**`

## Steps (Strict)

1. 单元测试（解析规则）先写到红：`tests/unit/test_parse_events.py`
2. 集成测试（bootstrap/diff/head_ok）先写到红：`tests/integration/*`
3. 实现：抽出可测试模块 `src/deepseek_neo_monitor/hf.py`（绿）
4. E2E：`tests/e2e/test_run_ps1.py` 与 `tests/e2e/test_task_scripts.py`
5. Live E2E（可选 gate）：`tests/e2e/test_live_monitor.py`（需要网络 + agent-browser）
