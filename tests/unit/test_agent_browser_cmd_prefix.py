import unittest
from unittest.mock import patch

from deepseek_neo_monitor import hf


class TestAgentBrowserCmdPrefix(unittest.TestCase):
    def test_cmd_shim_uses_cmd_exe(self) -> None:
        with patch("shutil.which", return_value=r"C:\Users\me\AppData\Roaming\npm\agent-browser.cmd"):
            prefix = hf.agent_browser_cmd_prefix()
        self.assertEqual(prefix[:2], ["cmd.exe", "/c"])

    def test_exe_uses_direct_exec(self) -> None:
        with patch("shutil.which", return_value=r"C:\bin\agent-browser.exe"):
            prefix = hf.agent_browser_cmd_prefix()
        self.assertEqual(prefix, [r"C:\bin\agent-browser.exe"])

