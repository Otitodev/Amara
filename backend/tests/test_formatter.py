import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from services.formatter import validate_script_mode
from services.formatter.cleanup import CleanupScriptFormatter


class CleanupScriptFormatterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.formatter = CleanupScriptFormatter()

    def test_faithful_mode_removes_markdown_noise(self) -> None:
        text = "# Overview\n\n- First point\n- Second point\n\nPage 2"
        result = self.formatter.format_script(text, "faithful")

        self.assertIn("Overview", result)
        self.assertIn("First point", result)
        self.assertNotIn("#", result)
        self.assertNotIn("Page 2", result)

    def test_audiobook_mode_rewrites_lists_and_tables(self) -> None:
        text = "## Pricing\n\n- Basic plan\n- Pro plan\n\nTier | Cost\nBasic | 10 dollars"
        result = self.formatter.format_script(text, "audiobook")

        self.assertIn("Pricing.", result)
        self.assertIn("Key points.", result)
        self.assertIn("Table summary.", result)
        self.assertNotIn("##", result)


class ScriptModeValidationTests(unittest.TestCase):
    def test_accepts_known_modes(self) -> None:
        self.assertEqual(validate_script_mode("Faithful"), "faithful")
        self.assertEqual(validate_script_mode("audiobook"), "audiobook")

    def test_rejects_unknown_mode(self) -> None:
        with self.assertRaises(ValueError):
            validate_script_mode("summary")


if __name__ == "__main__":
    unittest.main()
