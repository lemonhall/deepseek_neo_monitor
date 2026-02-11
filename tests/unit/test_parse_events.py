import unittest

from deepseek_neo_monitor import hf


SAMPLE = """
deepseek-ai's activity
HaoranWei published a model 15 days ago deepseek-ai/DeepSeek-OCR-2 Image-Text-to-Text
HaoranWei published a model 15 days ago deepseek-ai/DeepSeek-OCR-2 Image-Text-to-Text
"""


class TestParseEvents(unittest.TestCase):
    def test_extracts_published_model_event(self) -> None:
        events = hf.extract_published_model_events(SAMPLE)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].model_id, "DeepSeek-OCR-2")
        self.assertEqual(events[0].actor, "HaoranWei")

    def test_rejects_non_activity_text(self) -> None:
        with self.assertRaises(ValueError):
            hf.extract_published_model_events("hello world")

