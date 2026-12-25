#!/usr/bin/env python3
"""Tests for deutsch-numbers-fa. Stdlib unittest — no pytest needed:
    python3 -m unittest discover -s tests -v
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "deutsch-numbers-fa" / "scripts" / "deutsch_numbers_fa.py"
sys.path.insert(0, str(SCRIPT.parent))

from deutsch_numbers_fa import (  # noqa: E402
    anki_cards, breakdown, breakdown_fa, cardinal, check, fix, ordinal,
    parse, price_word, quiz, year_word,
)


class TestCardinal(unittest.TestCase):
    def test_basics(self):
        cases = {0: "null", 1: "eins", 2: "zwei", 11: "elf", 12: "zwölf",
                 13: "dreizehn", 16: "sechzehn", 17: "siebzehn",
                 20: "zwanzig", 21: "einundzwanzig", 30: "dreißig",
                 47: "siebenundvierzig", 60: "sechzig", 70: "siebzig",
                 99: "neunundneunzig", 100: "einhundert",
                 101: "einhunderteins", 121: "einhunderteinundzwanzig",
                 200: "zweihundert", 1000: "eintausend",
                 1001: "eintausendeins", 1100: "eintausendeinhundert",
                 21000: "einundzwanzigtausend",
                 101000: "einhunderteintausend",
                 999999: "neunhundertneunundneunzigtausend"
                         "neunhundertneunundneunzig"}
        for n, word in cases.items():
            self.assertEqual(cardinal(n), word, n)

    def test_million_milliarde(self):
        self.assertEqual(cardinal(1_000_000), "eine Million")
        self.assertEqual(cardinal(2_000_000), "zwei Millionen")
        self.assertEqual(cardinal(21_000_000), "einundzwanzig Millionen")
        self.assertEqual(cardinal(1_000_000_000), "eine Milliarde")
        self.assertEqual(cardinal(3_000_000_000), "drei Milliarden")
        self.assertEqual(
            cardinal(1_234_567),
            "eine Million zweihundertvierunddreißigtausend"
            "fünfhundertsiebenundsechzig")

    def test_negative_and_range(self):
        self.assertEqual(cardinal(-7), "minus sieben")
        with self.assertRaises(ValueError):
            cardinal(10**12)
        with self.assertRaises(TypeError):
            cardinal(1.5)  # type: ignore[arg-type]


class TestOrdinal(unittest.TestCase):
    def test_irregulars(self):
        self.assertEqual([ordinal(n) for n in (1, 2, 3, 7, 8)],
                         ["erste", "zweite", "dritte", "siebte", "achte"])

    def test_te_ste(self):
        cases = {4: "vierte", 6: "sechste", 11: "elfte", 13: "dreizehnte",
                 19: "neunzehnte", 20: "zwanzigste",
                 21: "einundzwanzigste", 30: "dreißigste",
                 100: "einhundertste", 101: "einhunderterste",
                 121: "einhunderteinundzwanzigste",
                 1000: "eintausendste", 1021: "eintausendeinundzwanzigste"}
        for n, word in cases.items():
            self.assertEqual(ordinal(n), word, n)

    def test_range(self):
        with self.assertRaises(ValueError):
            ordinal(0)
        with self.assertRaises(ValueError):
            ordinal(1_000_000)


class TestParse(unittest.TestCase):
    def test_roundtrip_cardinal(self):
        for n in range(0, 20001):
            self.assertEqual(parse(cardinal(n)), n, n)
        for n in (99999, 101000, 999999, 1_000_000, 2_000_000,
                  21_000_000, 1_234_567, 999_999_999_999):
            self.assertEqual(parse(cardinal(n)), n, n)

    def test_roundtrip_ordinal(self):
        for n in range(1, 5001):
            self.assertEqual(parse(ordinal(n)), n, n)

    def test_variants(self):
        self.assertEqual(parse("Einundzwanzig"), 21)
        self.assertEqual(parse("eine Million"), 1_000_000)
        self.assertEqual(parse("minus sieben"), -7)
        self.assertEqual(parse("hundert"), 100)
        self.assertEqual(parse("tausend"), 1000)

    def test_rejects_garbage(self):
        for bad in ("", "banane", "zwanzigundeins", "einsundzwanzig",
                    "sechszig", "zwei bananen"):
            with self.assertRaises(ValueError, msg=bad):
                parse(bad)


class TestYearPrice(unittest.TestCase):
    def test_years(self):
        self.assertEqual(year_word(1998), "neunzehnhundertachtundneunzig")
        self.assertEqual(year_word(1900), "neunzehnhundert")
        self.assertEqual(year_word(2026), "zweitausendsechsundzwanzig")
        self.assertEqual(year_word(2000), "zweitausend")

    def test_prices(self):
        self.assertEqual(price_word("29,99"),
                         "neunundzwanzig Euro neunundneunzig Cent")
        self.assertEqual(price_word("1,00"), "ein Euro")
        self.assertEqual(price_word("0,50"), "fünfzig Cent")
        self.assertEqual(price_word("1.234,56"),
                         "eintausendzweihundertvierunddreißig Euro "
                         "sechsundfünfzig Cent")
        with self.assertRaises(ValueError):
            price_word("abc")


class TestBreakdown(unittest.TestCase):
    def test_unit_before_ten_explained(self):
        text = breakdown_fa(47)
        self.assertIn("siebenundvierzig", text)
        self.assertIn("یکان را قبل از دهگان", text)

    def test_parts_sum(self):
        for n in (47, 1234, 21000, 999):
            self.assertEqual(sum(p["value"] for p in breakdown(n)), n, n)


class TestCheck(unittest.TestCase):
    def rules(self, text):
        return {f.rule for f in check(text)}

    def test_each_rule(self):
        cases = {
            "DNM-01": "ich bin einsundzwanzig",
            "DNM-02": "zwanzigundeins euro",
            "DNM-03": "sechszig cent",
            "DNM-04": "siebenzig cent",
            "DNM-05": "dreizig euro",
            "DNM-06": "ein und zwanzig tage",
            "DNM-07": "der dreite tag",
            "DNM-08": "47 (siebenunddreißig) euro",
            "DNM-09": "einzehn kinder",
            "DNM-10": "zwei Million menschen",
            "DNM-11": "am zwanzigte mai",
        }
        for rule, text in cases.items():
            self.assertIn(rule, self.rules(text), text)

    def test_clean_text(self):
        text = ("einundzwanzig sechzehn siebzehn dreißig erste dritte achte "
                "zwanzigste dreizehnte zwei Millionen eine Million "
                "47 (siebenundvierzig) sechste siebte")
        self.assertEqual(check(text), [])

    def test_swiss_spelling_is_warning(self):
        findings = check("dreissig euro")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].severity, "warning")

    def test_fixture(self):
        text = (ROOT / "tests" / "fixtures" / "sample-de.txt").read_text(
            encoding="utf-8")
        self.assertGreaterEqual(len(check(text)), 8)
        clean = (ROOT / "tests" / "fixtures" / "sample-clean-de.txt").read_text(
            encoding="utf-8")
        self.assertEqual(check(clean), [])


class TestFix(unittest.TestCase):
    def test_fix_roundtrip(self):
        text = ("einsundzwanzig, zwanzigundeins, sechszig, ein und dreißig, "
                "zwei hundert, der dreite tag, zwei Million menschen")
        fixed = fix(text)
        self.assertEqual(check(fixed), [], fixed)

    def test_fix_never_touches_mismatch(self):
        text = "47 (siebenunddreißig) euro"
        self.assertEqual(fix(text), text)

    def test_fix_preserves_sentence_capital(self):
        self.assertTrue(fix("Ein und zwanzig tage.").startswith("Einundzwanzig"))


class TestQuizAnki(unittest.TestCase):
    def test_quiz_seeded_and_correct(self):
        items = quiz("A1", 10, seed=42)
        self.assertEqual(items, quiz("A1", 10, seed=42))
        for item in items:
            if item["kind"] == "say":
                self.assertEqual(item["answer"], cardinal(item["value"]))
            elif item["kind"] == "parse":
                self.assertEqual(int(item["answer"]), item["value"])

    def test_quiz_levels(self):
        for level in ("A1", "A2", "B1"):
            self.assertEqual(len(quiz(level, 5, seed=1)), 5)

    def test_anki(self):
        cards = anki_cards()
        self.assertEqual(len(cards), 240)
        self.assertIn(("21", "einundzwanzig",
                       "deutsch-numbers-fa cardinal"), cards)


class TestCli(unittest.TestCase):
    def run_cli(self, *args, stdin=""):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True, text=True, input=stdin)

    def test_say_parse(self):
        self.assertEqual(self.run_cli("say", "47").stdout.strip(),
                         "siebenundvierzig")
        self.assertEqual(self.run_cli("parse", "siebenundvierzig").stdout.strip(),
                         "47")

    def test_check_exit_codes(self):
        self.assertEqual(self.run_cli("check", "einsundzwanzig").returncode, 1)
        self.assertEqual(self.run_cli("check", "einundzwanzig").returncode, 0)

    def test_json(self):
        out = self.run_cli("say", "21", "--json").stdout
        self.assertEqual(json.loads(out)["result"], "einundzwanzig")

    def test_bad_input_exit_2(self):
        self.assertEqual(self.run_cli("parse", "banane").returncode, 2)


if __name__ == "__main__":
    unittest.main()
