## deepseek_neo_monitor

每 30 分钟检查一次 HuggingFace `deepseek-ai` 的 Activity Feed：

- 目标页面：`https://huggingface.co/organizations/deepseek-ai/activity/all`
- 只在检测到 **“published a model”** 的新条目（新模型发布）时提醒
- 为避免假消息：提醒前会对新模型页面做一次 200/可访问性校验；解析异常时不会更新状态

### 一次性运行（手动）

```powershell
pwsh -NoProfile -File .\scripts\run.ps1
```

### 测试（塔山 Gate）

```powershell
pwsh -NoProfile -File .\scripts\run-tests.ps1
pwsh -NoProfile -File .\scripts\run-tests.ps1 -Live
```

### 安装/卸载定时任务（每 30 分钟）

```powershell
pwsh -NoProfile -File .\scripts\install-task.ps1
pwsh -NoProfile -File .\scripts\uninstall-task.ps1
```

只想先看看会做什么（不真正安装/卸载）：

```powershell
pwsh -NoProfile -File .\scripts\install-task.ps1 -WhatIf
pwsh -NoProfile -File .\scripts\uninstall-task.ps1 -WhatIf
```

### 代理（可选）

如果你在本机已通过环境变量配置代理（例如 Clash/CFW），脚本会自动继承：

```powershell
$env:HTTP_PROXY='http://127.0.0.1:7897'
$env:HTTPS_PROXY='http://127.0.0.1:7897'
```
