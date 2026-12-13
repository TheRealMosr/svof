"""Exercise the shipped NameDB HONOURS patterns against old and current replies."""

import json
from pathlib import Path
import re
import unittest


TRIGGERS = (
    Path(__file__).resolve().parents[1]
    / "src/triggers/svo (namedb)/Data Capture/Honors on a person/triggers.json"
)


class HonorsPatternsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TRIGGERS.open(encoding="utf-8") as source:
            cls.honors = next(item for item in json.load(source) if item["name"] == "Honors")
        cls.age = next(item for item in cls.honors["children"] if item["name"] == "Age")
        cls.hidden = next(item for item in cls.honors["children"] if item["name"] == "Age hidden")

    def assert_birth_fields(self, birth_line, expected):
        matches = [
            match for entry in self.age["patterns"]
            if (match := re.search(entry["pattern"], birth_line))
        ]
        self.assertEqual(len(matches), 1)
        # Mudlet's matches[3..5] are regex groups 2..4, read by Age.lua.
        self.assertEqual(matches[0].groups()[1:], expected)

    def test_split_reply(self):
        cases = [
            ("He is 165 years old.",
             "He was born on the 2nd of Scarlatan, 856 years after the fall of the Seleucarian Empire.",
             ("2", "Scarlatan", "856")),
            ("She is 34 years old.",
             "She was born on the 4th of Phaestian, 987 years after the fall of the Seleucarian Empire.",
             ("4", "Phaestian", "987")),
        ]
        for opening, birth_line, expected in cases:
            with self.subTest(line=opening):
                self.assertTrue(any(re.search(entry["pattern"], opening) for entry in self.honors["patterns"]))
            with self.subTest(line=birth_line):
                self.assert_birth_fields(birth_line, expected)

    def test_legacy_combined_reply(self):
        line = (
            "He is 165 years old, having been born on the 2nd of Scarlatan, "
            "856 years after the fall of the Seleucarian Empire."
        )
        self.assertTrue(any(re.search(entry["pattern"], line) for entry in self.honors["patterns"]))
        self.assert_birth_fields(line, ("2", "Scarlatan", "856"))

    def test_hidden_birth_date(self):
        for pronoun in ("His", "Her"):
            with self.subTest(pronoun=pronoun):
                line = f"{pronoun} date of birth is hidden by the sand of Aeon."
                self.assertTrue(any(re.search(entry["pattern"], line) for entry in self.honors["patterns"]))
                self.assertTrue(any(
                    entry["type"] == "exactMatch" and entry["pattern"] == line
                    for entry in self.hidden["patterns"]
                ))
                self.assertFalse(any(re.search(entry["pattern"], line) for entry in self.age["patterns"]))

    def test_birthday_announcement_is_not_an_honors_reply(self):
        line = "He is 165 years old today!"
        self.assertFalse(any(re.search(entry["pattern"], line) for entry in self.honors["patterns"]))


if __name__ == "__main__":
    unittest.main()
