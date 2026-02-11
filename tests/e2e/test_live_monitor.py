import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class TestLiveMonitor(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("RUN_LIVE_E2E") == "1", "set RUN_LIVE_E2E=1 to enable live test")
    def test_live_monitor_bootstrap_then_no_new(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as td:
            state_path = Path(td) / "state.json"
            p1 = subprocess.run(
                ["python", str(repo / "scripts" / "monitor_deepseek_hf.py"), "--json", "--state", str(state_path)],
                text=True,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                cwd=repo,
                timeout=240,
            )
            self.assertEqual(p1.returncode, 0, p1.stderr)

            p2 = subprocess.run(
                ["python", str(repo / "scripts" / "monitor_deepseek_hf.py"), "--json", "--state", str(state_path)],
                text=True,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                cwd=repo,
                timeout=240,
            )
            self.assertIn(p2.returncode, (0, 2), p2.stderr)

