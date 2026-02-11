import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class TestRunPs1(unittest.TestCase):
    def test_run_ps1_works(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as td:
            state_path = Path(td) / "state.json"
            log_path = Path(td) / "run.log"
            proc = subprocess.run(
                [
                    "pwsh",
                    "-NoProfile",
                    "-File",
                    str(repo / "scripts" / "run.ps1"),
                ],
                text=True,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                cwd=repo,
                timeout=180,
                env={
                    **os.environ,
                    "DEEPSEEK_MONITOR_STATE_PATH": str(state_path),
                    "DEEPSEEK_MONITOR_LOG_PATH": str(log_path),
                },
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(state_path.exists())
            # state.json should be valid json
            json.loads(state_path.read_text(encoding="utf-8"))
