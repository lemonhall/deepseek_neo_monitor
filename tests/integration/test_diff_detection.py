import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from deepseek_neo_monitor import hf


BODY_V1 = """
deepseek-ai's activity
HaoranWei published a model 15 days ago deepseek-ai/DeepSeek-OCR-2 Image-Text-to-Text
"""

BODY_V2 = """
deepseek-ai's activity
HaoranWei published a model 15 days ago deepseek-ai/DeepSeek-OCR-2 Image-Text-to-Text
Someone published a model 1 days ago deepseek-ai/DeepSeek-New-1 Text Generation
"""


class TestDiffDetection(unittest.TestCase):
    def test_new_model_returns_code_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            state_path = Path(td) / "state.json"
            state_path.write_text(
                json.dumps({"seen_published_models": ["DeepSeek-OCR-2"], "last_check_at": "x"}, ensure_ascii=False),
                encoding="utf-8",
            )

            def fake_run(_session: str, *args: str, **kwargs: object) -> str:
                if args[:3] == ("get", "text", "body"):
                    return BODY_V2
                return ""

            with patch.object(hf, "run_agent_browser", new=fake_run), patch.object(hf, "head_ok", return_value=(True, 200, None)):
                code, payload = hf.check_activity_feed(state_path=state_path, session="test")

            self.assertEqual(code, 2)
            self.assertEqual(len(payload["new_published_models"]), 1)
            self.assertEqual(payload["new_published_models"][0]["model_id"], "DeepSeek-New-1")

