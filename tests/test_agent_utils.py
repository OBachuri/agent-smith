import unittest

from src.agent_utils import extract_python_blocks


class PythonBlockTests(unittest.TestCase):
    def test_unclosed_fences_recover_only_valid_python(self) -> None:
        for fence in ("```python", "```"):
            with self.subTest(fence=fence):
                self.assertEqual(extract_python_blocks(fence + "\nprint(1)"),
                                 ["\nprint(1)"])
                self.assertEqual(extract_python_blocks(fence + "\nprint("),
                                 [])
                complete = fence + "\nprint(1)\n```\n"
                self.assertEqual(extract_python_blocks(complete + fence),
                                 ["\nprint(1)\n"])

    def test_python_fences_take_precedence(self) -> None:
        text = "```\nprint(1)\n```\n```python\nprint(2)\n```"
        self.assertEqual(extract_python_blocks(text), ["\nprint(2)\n"])

    def test_unlabeled_fences_require_valid_python(self) -> None:
        text = "```\nthis is not Python!\n```\n```\nprint(2)\n```"
        self.assertEqual(extract_python_blocks(text), ["\nprint(2)\n"])
