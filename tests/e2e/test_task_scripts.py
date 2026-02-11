import os
import subprocess
import unittest
from pathlib import Path


class TestTaskScriptsWhatIf(unittest.TestCase):
    def test_install_task_whatif(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        proc = subprocess.run(
            ["pwsh", "-NoProfile", "-File", str(repo / "scripts" / "install-task.ps1"), "-WhatIf"],
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            cwd=repo,
            timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("DeepSeekNeoMonitor", proc.stdout)

    def test_uninstall_task_whatif(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        proc = subprocess.run(
            ["pwsh", "-NoProfile", "-File", str(repo / "scripts" / "uninstall-task.ps1"), "-WhatIf"],
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            cwd=repo,
            timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("DeepSeekNeoMonitor", proc.stdout)

