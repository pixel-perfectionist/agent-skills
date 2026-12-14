"""Offline tests for voice_lint.py."""

import contextlib
import io
import unittest
from unittest.mock import patch

import voice_lint


def labels(text):
    errors, warnings = voice_lint.check(text)
    return errors, [warning.split(" (")[0] for warning in warnings]


class VoiceLintTests(unittest.TestCase):
    def test_shapes_that_read_as_generated_are_warnings(self):
        cases = {
            "This isn't just a style fix, it's a correctness fix.": "contrast",
            "The hint should be treated as helper text rather than an error.": "contrast",
            "Could we move the check, making the flow easier to follow?": "'-ing' tail",
            "This hook serves as the single source of truth.": "say 'is' or 'has'",
            "This lays the groundwork for offline mode.": "importance claim",
            "This matters because users on slow networks hit it first.": "importance claim",
            "Refactored the uploader while preserving existing behavior.": "process talk",
            "This could potentially cause a race.": "hedge",
            "It's generally considered best practice to avoid default exports.": "unnamed authority",
            "You're absolutely right! I updated it.": "service-desk tone",
            "Could we split this to improve readability?": "quality word",
            "He worked in connection with the export team.": "vague link",
            "The cause - a stale cache.": "spaced hyphen",
            "Additionally, the tests pass.": "filler phrase",
        }
        for text, label in cases.items():
            with self.subTest(text=text):
                errors, warnings = labels(text)
                self.assertEqual(errors, [])
                self.assertTrue(any(warning.startswith(label) for warning in warnings), warnings)

    def test_russian_officialese_padding_and_shapes_are_warnings(self):
        cases = {
            "В рамках данной задачи поменял формат.": "official Russian",
            "Добрый день! Посмотришь #212?": "Russian padding",
            "Это не просто фикс, а новая логика.": "Russian shape that reads as generated",
            "Кэш сбрасывается раньше, что позволяет не ждать.": "Russian shape that reads as generated",
        }
        for text, label in cases.items():
            with self.subTest(text=text):
                self.assertTrue(any(warning.startswith(label) for warning in labels(text)[1]), labels(text))

    def test_dashes_emoji_and_ai_attribution_are_errors(self):
        for text in ("One thing \u2014 another.", "Причина \u2014 кэш.", "Ten \u2013 twenty.",
                     "Nice \U0001F389", "Drafted with Claude.", "This note is AI-generated."):
            with self.subTest(text=text):
                self.assertNotEqual(labels(text)[0], [])

    def test_plain_specific_wording_passes(self):
        for text in (
            "Selecting by id would be clearer: `#summary` and `#notes`.",
            "Nit: for consistency with `SaveDialog`, could we name it `onSave`?",
            "The label aligns with the input at 320 px.",
            "Could we check the class instead? With this the tests pass for me.",
            "It retries once at most, so a revoked token fails on the second 401.",
            "Exports over 10 MB used to time out. Now they finish in about 6 s.",
            "Поменял формат выгрузки. Старые отчёты открываются, новые на 30% меньше.",
            "Данные в кэше живут 5 минут.",
            "Could we keep `a \u2014 b` and `rather than`?\n\n```md\nThis serves as the gate.\n```",
        ):
            with self.subTest(text=text):
                self.assertEqual(voice_lint.check(text), ([], []))

    def test_command_line_exits_1_only_on_errors(self):
        for text, code in (("Could we add a test?", 0), ("One \u2014 two.", 1)):
            with self.subTest(text=text), patch("sys.stdin", io.StringIO(text)):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(voice_lint.main([]), code)


if __name__ == "__main__":
    unittest.main()
