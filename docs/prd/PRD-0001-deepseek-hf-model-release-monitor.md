# PRD-0001: DeepSeek HuggingFace 新模型发布监控

## Vision

作为“柠檬叔”，我希望在 DeepSeek（`deepseek-ai`）在 HuggingFace 发布新模型时，能在 **30 分钟内**收到提醒；提醒必须建立在可验证事实之上（不报假消息）。

## Background

目标页面：`https://huggingface.co/organizations/deepseek-ai/activity/all`

页面的 Activity Feed 会出现类似条目：

- `published a model`
- `deepseek-ai/<ModelId>`

## Scope

### In Scope

- 定时抓取 Activity Feed（默认每 30 分钟）
- 仅识别并处理 **“published a model”** 事件（新模型发布）
- 状态持久化：首次运行建立基线，后续运行做差异检测
- Windows 提醒（桌面气泡通知）+ 日志落盘

### Out of Scope（明确不做）

- 不监控 `updated a model`（模型更新）
- 不做 HuggingFace 登录（仅在匿名可访问范围内工作）
- 不做邮件/微信/钉钉推送（后续迭代另开 PRD/ECN）

## Definitions

- **Published Model Event**：Activity Feed 中出现 `published a model` 且包含 `deepseek-ai/<ModelId>` 的条目
- **Baseline**：第一次运行时看到的所有 Published Model Event 的 `ModelId` 集合
- **New Model**：当前运行看到的 Published Model Event 的 `ModelId` 不在 Baseline/历史已见集合中

## Requirements

### REQ-0001-001（抓取）

- 系统必须能打开并读取 Activity Feed 页面正文文本（由 `agent-browser` 完成）。
- 验收：本地运行 `scripts/run.ps1`，退出码为 0 或 2，并在 `data/run.log` 追加一条记录。

### REQ-0001-002（解析）

- 系统必须从页面文本中提取 Published Model Event 列表：`actor`、`when_text`（若能解析）、`model_id`。
- 验收：单元测试覆盖：
  - 能从示例文本中提取 `DeepSeek-OCR-2`
  - 能去重（同一个 `model_id` 不重复出现）
  - 页面文本不符合预期时抛出异常（拒绝更新状态）

### REQ-0001-003（首次运行不提醒）

- 若状态文件不存在，则本次运行只写入 Baseline，不触发提醒。
- 验收：E2E（本机）用独立 state 文件跑一次，返回码为 0，且 payload 包含 `note: bootstrap...`。

### REQ-0001-004（差异检测）

- 非首次运行时，系统必须检测新发布的模型（New Model）。
- 验收：集成测试（mock `agent-browser` 返回）：
  - 初次 baseline 后，新增 `model_id` 触发 “new model” 分支（退出码 2）

### REQ-0001-005（反假消息：可验证）

- 只有在同时满足以下条件时才允许发出提醒：
  1) Activity Feed 中出现 New Model 的 `published a model` 事件；
  2) 新模型页面满足：
     - `HEAD` 返回 `2xx/3xx`（ok），或
     - `HEAD` 返回 `401/403`（restricted，允许提醒但需要提示“可能需要登录/受限”）
- 解析失败/结构变化时：不更新状态、不提醒（返回码 1）。
- 验收：集成测试覆盖：
  - `head_ok` 200/401/403/404 分支

### REQ-0001-006（提醒与日志）

- 当检测到 New Model 时，必须：
  - Windows 桌面气泡通知（包含模型 id）
  - `data/run.log` 记录 NEW/OK/ERROR
- 验收：E2E 覆盖：
  - `scripts/run.ps1` 正常执行并写日志（通知本身不做强制断言）

### REQ-0001-007（计划任务）

- 提供安装/卸载 Windows 计划任务脚本：
  - 每 30 分钟运行一次
  - 支持 `-WhatIf`（只预览不实际安装/卸载）
- 验收：E2E 覆盖：
  - `scripts/install-task.ps1 -WhatIf` / `scripts/uninstall-task.ps1 -WhatIf` 退出码 0

