import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from deepseek_neo_monitor import hf


FIXTURE_BODY = """
deepseek-ai's activity
HaoranWei published a model 15 days ago deepseek-ai/DeepSeek-OCR-2 Image-Text-to-Text
"""


class TestBootstrap(unittest.TestCase):
    def test_bootstrap_creates_baseline_and_no_alert(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            state_path = Path(td) / "state.json"

            def fake_run(_session: str, *args: str, **kwargs: object) -> str:
                if args[:3] == ("get", "text", "body"):
                    return FIXTURE_BODY
                return ""

            with patch.object(hf, "run_agent_browser", new=fake_run):
                code, payload = hf.check_activity_feed(state_path=state_path, session="test")

            self.assertEqual(code, 0)
            self.assertIn("note", payload)
            self.assertTrue(state_path.exists())
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertIn("DeepSeek-OCR-2", state["seen_published_models"])

