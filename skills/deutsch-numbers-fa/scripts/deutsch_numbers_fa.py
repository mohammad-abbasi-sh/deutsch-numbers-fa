#!/usr/bin/env python3
"""deutsch-numbers-fa — German number words, deterministically, for Persian speakers.

Zero-dependency (Python stdlib only). Cardinal + ordinal generation,
German number-word parsing, a checker for the mistakes Persian-speaking
learners (and agents writing for them) actually make, year/price reading,
Persian breakdowns, quizzes and Anki export.

German says the unit before the ten: 21 is *einundzwanzig* ("one-and-twenty"),
the exact opposite of Persian «بیست و یک». Every number under a million is
one word. This tool exists so nobody has to build those words from memory.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from dataclasses import asdict, dataclass

ONES = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben",
        "acht", "neun", "zehn", "elf", "zwölf"]
TEENS = {13: "dreizehn", 14: "vierzehn", 15: "fünfzehn", 16: "sechzehn",
         17: "siebzehn", 18: "achtzehn", 19: "neunzehn"}
TENS = {20: "zwanzig", 30: "dreißig", 40: "vierzig", 50: "fünfzig",
        60: "sechzig", 70: "siebzig", 80: "achtzig", 90: "neunzig"}
UNIT_COMPOUND = {1: "ein", 2: "zwei", 3: "drei", 4: "vier", 5: "fünf",
                 6: "sechs", 7: "sieben", 8: "acht", 9: "neun"}
ORDINAL_IRREGULAR = {1: "erste", 2: "zweite", 3: "dritte", 7: "siebte", 8: "achte"}

MAX_CARDINAL = 999_999_999_999  # below eine Billion (German Billion = 10^12)
MAX_ORDINAL = 999_999

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_num(n: int) -> str:
    return str(n).translate(FA_DIGITS)


# ---------------------------------------------------------------- generation
def _under_100(n: int) -> str:
    if n < 13:
        return ONES[n]
    if n < 20:
        return TEENS[n]
    ten, unit = divmod(n, 10)
    if unit == 0:
        return TENS[n]
    return f"{UNIT_COMPOUND[unit]}und{TENS[ten * 10]}"


def _under_1000(n: int) -> str:
    if n < 100:
        return _under_100(n)
    hundred, rest = divmod(n, 100)
    word = f"{UNIT_COMPOUND[hundred]}hundert"
    if rest:
        word += _under_100(rest)
    return word


def _compound_form(word: str) -> str:
    """eins -> ein when another element follows (eintausend, einhunderteintausend)."""
    if word.endswith("eins"):
        return word[:-4] + "ein"
    return word


def _under_million(n: int) -> str:
    if n < 1000:
        return _under_1000(n)
    thousand, rest = divmod(n, 1000)
    word = _compound_form(_under_1000(thousand)) + "tausend"
    if rest:
        word += _under_1000(rest)
    return word


def cardinal(n: int) -> str:
    """German cardinal number word, 0 .. 999,999,999,999 (negatives allowed)."""
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("cardinal() needs an int")
    if abs(n) > MAX_CARDINAL:
        raise ValueError(f"out of range: |n| must be <= {MAX_CARDINAL}")
    if n < 0:
        return "minus " + cardinal(-n)
    if n < 1_000_000:
        return _under_million(n)
    parts: list[str] = []
    milliards, rest = divmod(n, 1_000_000_000)
    millions, rest = divmod(rest, 1_000_000)
    if milliards:
        parts.append("eine Milliarde" if milliards == 1
                     else f"{_under_million(milliards)} Milliarden")
    if millions:
        parts.append("eine Million" if millions == 1
                     else f"{_under_million(millions)} Millionen")
    if rest:
        parts.append(_under_million(rest))
    return " ".join(parts)


def ordinal(n: int) -> str:
    """German ordinal (erste, zweite, ..., einundzwanzigste), 1 .. 999,999.

    Returns the undeclined stem form used before a noun in the nominative
    feminine/neuter pattern taught at A1-A2 (der erste Tag, die erste Woche
    take endings on top of this stem in other cases/genders).
    """
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("ordinal() needs an int")
    if not 1 <= n <= MAX_ORDINAL:
        raise ValueError(f"ordinal range is 1..{MAX_ORDINAL}")
    if n in ORDINAL_IRREGULAR:
        return ORDINAL_IRREGULAR[n]
    if n >= 1000 and n % 1000:
        return cardinal(n - n % 1000) + ordinal(n % 1000)
    if n >= 100 and n % 100:
        return cardinal(n - n % 100) + ordinal(n % 100)
    if n < 20:
        return cardinal(n) + "te"
    return cardinal(n) + "ste"


def year_word(n: int) -> str:
    """How a year is read aloud: 1998 neunzehnhundertachtundneunzig,
    2026 zweitausendsechsundzwanzig."""
    if 1100 <= n <= 1999:
        hundred, rest = divmod(n, 100)
        word = _under_100(hundred) + "hundert"
        if rest:
            word += _under_100(rest)
        return word
    return cardinal(n)


def price_word(amount: str) -> str:
    """'29,99' / '29.99' / '29' -> neunundzwanzig Euro neunundneunzig Cent."""
    text = amount.strip().replace("€", "").strip()
    if "," in text and "." in text:  # 1.234,56 German grouping
        text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        text = text.replace(",", ".")
    if not re.fullmatch(r"\d+(\.\d{1,2})?", text):
        raise ValueError(f"not a price: {amount!r} (use e.g. 29,99)")
    euros_s, _, cents_s = text.partition(".")
    euros, cents = int(euros_s), int((cents_s + "00")[:2]) if cents_s else 0
    parts = []
    if euros or not cents:
        parts.append(("ein" if euros == 1 else cardinal(euros)) + " Euro")
    if cents:
        parts.append(("ein" if cents == 1 else cardinal(cents)) + " Cent")
    return " ".join(parts)


# ------------------------------------------------------------------- parsing
_WORD_VALUES: dict[str, int] = {w: i for i, w in enumerate(ONES)}
_WORD_VALUES.update({w: n for n, w in TEENS.items()})
_WORD_VALUES.update({w: n for n, w in TENS.items()})
_WORD_VALUES["ein"] = 1
_UNIT_WORDS = {w: n for n, w in UNIT_COMPOUND.items()}


def _parse_under_million(s: str) -> int:
    if s in _WORD_VALUES:
        return _WORD_VALUES[s]
    if "tausend" in s:
        left, _, right = s.partition("tausend")
        head = _parse_under_million(left) if left else 1
        if not 1 <= head <= 999:
            raise ValueError(f"bad thousands part in {s!r}")
        tail = _parse_under_million(right) if right else 0
        if tail > 999:
            raise ValueError(f"bad remainder in {s!r}")
        return head * 1000 + tail
    if "hundert" in s:
        left, _, right = s.partition("hundert")
        head = _UNIT_WORDS.get(left, 1 if left == "" else None)
        if head is None:
            raise ValueError(f"bad hundreds part in {s!r}")
        tail = _parse_under_million(right) if right else 0
        if tail > 99:
            raise ValueError(f"bad remainder in {s!r}")
        return head * 100 + tail
    if "und" in s:
        left, _, right = s.partition("und")
        unit = _UNIT_WORDS.get(left)
        ten = _WORD_VALUES.get(right)
        if unit is None or ten is None or ten % 10 or not 20 <= ten <= 90:
            raise ValueError(f"bad unit-und-ten form {s!r}")
        return unit + ten
    raise ValueError(f"not a German number word: {s!r}")


def parse(text: str) -> int:
    """German number word -> int. Accepts cardinals and ordinals,
    'eine Million ...', 'minus ...', any case."""
    s = " ".join(text.strip().lower().split())
    if not s:
        raise ValueError("empty input")
    sign = 1
    if s.startswith("minus "):
        sign, s = -1, s[6:]
    # ordinal stems
    for word, value in (("erste", 1), ("dritte", 3), ("siebte", 7), ("achte", 8)):
        if s == word:
            return sign * value
    total = 0
    for scale_word, scale in (("milliarden", 10**9), ("milliarde", 10**9),
                              ("millionen", 10**6), ("million", 10**6)):
        if scale_word in s:
            left, _, right = s.partition(scale_word)
            left, right = left.strip(), right.strip()
            head = 1 if left in ("", "eine", "ein") else _parse_under_million(
                left.replace(" ", ""))
            total += head * scale
            s = right
    if s:
        compact = s.replace(" ", "").replace("-", "")
        try:
            total += _parse_under_million(compact)
        except ValueError:
            # ordinal with irregular tail: einhunderterste, eintausenddritte
            for word, value in (("erste", 1), ("dritte", 3),
                                ("siebte", 7), ("achte", 8)):
                if compact.endswith(word) and len(compact) > len(word):
                    total += _parse_under_million(compact[: -len(word)]) + value
                    break
            else:
                # ordinal: strip -ste / -te and retry (einundzwanzigste, zweite)
                for suffix in ("ste", "te"):
                    if compact.endswith(suffix):
                        try:
                            total += _parse_under_million(
                                compact[: -len(suffix)])
                        except ValueError:
                            continue
                        break
                else:
                    raise
    return sign * total


# ------------------------------------------------------------------ breakdown
def breakdown(n: int) -> list[dict]:
    """Explain the construction in Persian: [(part, fa gloss, value), ...]."""
    word = cardinal(n)
    if n < 0 or n >= 1_000_000:
        return [{"part": word, "fa": f"یعنی {fa_num(n)}", "value": n}]
    if n < 20 or (n < 100 and n % 10 == 0):
        return [{"part": word, "fa": f"واژهٔ حفظی، یعنی {fa_num(n)}", "value": n}]
    parts: list[dict] = []
    rest = n
    if rest >= 1000:
        t, rest = divmod(rest, 1000)
        parts.append({"part": _compound_form(_under_1000(t)) + "tausend",
                      "fa": f"{fa_num(t)} هزار", "value": t * 1000})
    if rest >= 100:
        h, rest = divmod(rest, 100)
        parts.append({"part": f"{UNIT_COMPOUND[h]}hundert",
                      "fa": f"{fa_num(h)} صد", "value": h * 100})
    if rest >= 20 and rest % 10:
        unit, ten = rest % 10, rest - rest % 10
        parts.append({"part": UNIT_COMPOUND[unit], "fa": f"یکان {fa_num(unit)}",
                      "value": unit})
        parts.append({"part": "und", "fa": "و", "value": 0})
        parts.append({"part": TENS[ten], "fa": f"دهگان {fa_num(ten)}",
                      "value": ten})
    elif rest:
        parts.append({"part": _under_100(rest), "fa": fa_num(rest), "value": rest})
    return parts


def breakdown_fa(n: int) -> str:
    word = cardinal(n)
    parts = breakdown(n)
    if len(parts) == 1:
        return f"{fa_num(n)} = {word} — {parts[0]['fa']}"
    joined = " + ".join(p["part"] for p in parts)
    note = ""
    if 20 < n % 100 < 100 and n % 10:
        note = ("؛ آلمانی یکان را قبل از دهگان می‌گوید، برعکس فارسی"
                " («بیست و یک» در برابر einundzwanzig)")
    return f"{fa_num(n)} = {word} ← {joined}{note}"


# ------------------------------------------------------------------- checker
@dataclass
class Finding:
    rule: str
    severity: str  # error | warning
    found: str
    suggestion: str
    message: str  # Persian explanation


_TEN_WORDS = "|".join(TENS.values())
_UNIT_RE = "ein|eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun"

# (rule, severity, regex, replacement-or-callable, message)
_TOKEN_RULES = [
    ("DNM-01", "error", re.compile(rf"\beinsund({_TEN_WORDS})\b"),
     lambda m: f"einund{m.group(1)}",
     "در ترکیب، eins به ein کوتاه می‌شود: einundzwanzig، نه einsundzwanzig."),
    ("DNM-03", "error", re.compile(r"\b(\w*?)sechs(zehn|zig)\b"),
     lambda m: f"{m.group(1)}sech{m.group(2)}",
     "sechs در ۱۶ و ۶۰ حرف s را از دست می‌دهد: sechzehn و sechzig."),
    ("DNM-04", "error", re.compile(r"\b(\w*?)sieben(zehn|zig)\b"),
     lambda m: f"{m.group(1)}sieb{m.group(2)}",
     "sieben در ۱۷ و ۷۰ کوتاه می‌شود: siebzehn و siebzig."),
    ("DNM-05", "error", re.compile(r"\b(\w*?)dreizig\b"),
     lambda m: f"{m.group(1)}dreißig",
     "۳۰ استثناست: dreißig با ß، نه dreizig."),
    ("DNM-05", "warning", re.compile(r"\b(\w*?)dreissig\b"),
     lambda m: f"{m.group(1)}dreißig",
     "dreissig املای سوئیسی است؛ در آلمان و اتریش dreißig بنویسید."),
    ("DNM-07", "error", re.compile(r"\b(einte|dreite|achtte|zweitte)\b"),
     lambda m: {"einte": "erste", "dreite": "dritte", "achtte": "achte",
                "zweitte": "zweite"}[m.group(1)],
     "عددهای ترتیبی ۱ و ۳ و ۸ بی‌قاعده‌اند: erste، dritte، achte."),
    ("DNM-07", "warning", re.compile(r"\bsiebente\b"),
     lambda m: "siebte",
     "شکل معیار امروزی siebte است؛ siebente قدیمی است."),
    ("DNM-09", "error", re.compile(r"\b(einzehn|einszehn|zweizehn|zweizig)\b"),
     lambda m: {"einzehn": "elf", "einszehn": "elf", "zweizehn": "zwölf",
                "zweizig": "zwanzig"}[m.group(1)],
     "۱۱ و ۱۲ و ۲۰ واژهٔ جدا دارند: elf، zwölf، zwanzig."),
    ("DNM-11", "error", re.compile(rf"\b(\w*?(?:{_TEN_WORDS}))te\b"),
     lambda m: f"{m.group(1)}ste",
     "ترتیبی دهگان‌ها پسوند -ste می‌گیرد: zwanzigste، نه zwanzigte."),
    ("DNM-11", "error",
     re.compile(r"\b(dreizehn|vierzehn|fünfzehn|sechzehn|siebzehn|achtzehn|"
                r"neunzehn|zehn|elf|zwölf)ste\b"),
     lambda m: f"{m.group(1)}te",
     "ترتیبی ۲ تا ۱۹ پسوند -te می‌گیرد: dreizehnte، نه dreizehnste."),
]


def _ten_before_unit(m: re.Match) -> str:
    ten_word, unit_word = m.group(1), m.group(2)
    unit = "ein" if unit_word in ("ein", "eins") else unit_word
    return f"{unit}und{ten_word}"


def check(text: str) -> list[Finding]:
    """Audit German text for number-word mistakes. Conservative: only
    forms that are unambiguously wrong (or a labelled warning) are flagged."""
    findings: list[Finding] = []
    low = text.lower()

    for rule, severity, pattern, repl, message in _TOKEN_RULES:
        for m in pattern.finditer(low):
            suggestion = repl(m) if callable(repl) else repl
            if suggestion != m.group(0):
                findings.append(Finding(rule, severity, m.group(0),
                                        suggestion, message))

    # DNM-02 ten before unit: zwanzigundeins (Persian order)
    for m in re.finditer(rf"\b({_TEN_WORDS})und({_UNIT_RE})\b", low):
        findings.append(Finding(
            "DNM-02", "error", m.group(0), _ten_before_unit(m),
            "آلمانی یکان را قبل از دهگان می‌گوید: einundzwanzig،"
            " نه zwanzigundeins (ترتیب فارسی)."))

    # DNM-06 split compounds: "ein und zwanzig", "zwei hundert"
    for m in re.finditer(rf"\b({_UNIT_RE}) und ({_TEN_WORDS})\b", low):
        unit = "ein" if m.group(1) in ("ein", "eins") else m.group(1)
        findings.append(Finding(
            "DNM-06", "error", m.group(0), f"{unit}und{m.group(2)}",
            "عددهای زیر یک میلیون یک واژه‌اند: سرهم بنویسید."))
    for m in re.finditer(rf"\b({_UNIT_RE}) (hundert|tausend)\b", low):
        unit = "ein" if m.group(1) in ("ein", "eins") else m.group(1)
        findings.append(Finding(
            "DNM-06", "error", m.group(0), f"{unit}{m.group(2)}",
            "عددهای زیر یک میلیون یک واژه‌اند: سرهم بنویسید."))

    # DNM-10 Million agreement
    for m in re.finditer(r"\b(zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn)"
                         r" (Million|Milliarde)\b", text):
        findings.append(Finding(
            "DNM-10", "error", m.group(0), f"{m.group(1)} {m.group(2)}en",
            "Million اسم است و جمعش Millionen می‌شود: zwei Millionen."))
    for m in re.finditer(r"\beine (Millionen|Milliarden)\b", low):
        findings.append(Finding(
            "DNM-10", "error", m.group(0), f"eine {m.group(1)[:-2]}",
            "با eine شکل مفرد می‌آید: eine Million."))

    # DNM-08 digit (word) / word (digit) mismatch — never auto-fixed
    for m in re.finditer(r"(\d[\d.]*)\s*\(([A-Za-zÄÖÜäöüß ]+)\)", text):
        digits = int(m.group(1).replace(".", ""))
        try:
            value = parse(m.group(2))
        except ValueError:
            continue
        if value != digits:
            findings.append(Finding(
                "DNM-08", "error", m.group(0),
                f"{digits} ({cardinal(digits)})",
                f"عدد و واژه نمی‌خوانند: {m.group(2).strip()} یعنی "
                f"{fa_num(value)}، نه {fa_num(digits)}."))
    for m in re.finditer(r"\b([A-Za-zÄÖÜäöüß]{4,})\s*\((\d[\d.]*)\)", text):
        try:
            value = parse(m.group(1))
        except ValueError:
            continue
        digits = int(m.group(2).replace(".", ""))
        if value != digits:
            findings.append(Finding(
                "DNM-08", "error", m.group(0),
                f"{cardinal(digits)} ({digits})",
                f"واژه و عدد نمی‌خوانند: {m.group(1)} یعنی {fa_num(value)}،"
                f" نه {fa_num(digits)}."))

    findings.sort(key=lambda f: (f.rule, f.found))
    # de-duplicate identical findings
    seen, unique = set(), []
    for f in findings:
        key = (f.rule, f.found, f.suggestion)
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


def _sub_preserve(pattern: re.Pattern, repl, text: str) -> str:
    """Case-insensitive sub; replacement is lowercased, then re-capitalised
    if the match started with a capital (sentence start)."""
    compiled = re.compile(pattern.pattern, re.IGNORECASE)

    def _repl(m: re.Match) -> str:
        out = repl(m).lower()
        if m.group(0)[:1].isupper():
            out = out[:1].upper() + out[1:]
        return out

    return compiled.sub(_repl, text)


def fix(text: str) -> str:
    """Apply the unambiguous corrections. DNM-08 mismatches are left alone:
    the tool cannot know whether the digit or the word is the real value."""
    out = text
    for _ in range(3):  # compounds can need a second pass
        before = out
        for _rule, severity, pattern, repl, _msg in _TOKEN_RULES:
            if severity == "error":
                out = _sub_preserve(pattern, repl, out)
        out = _sub_preserve(re.compile(rf"\b({_TEN_WORDS})und({_UNIT_RE})\b"),
                            _ten_before_unit, out)
        out = _sub_preserve(
            re.compile(rf"\b({_UNIT_RE}) und ({_TEN_WORDS})\b"),
            lambda m: ("ein" if m.group(1).lower() in ("ein", "eins")
                       else m.group(1)) + "und" + m.group(2), out)
        out = _sub_preserve(
            re.compile(rf"\b({_UNIT_RE}) (hundert|tausend)\b"),
            lambda m: ("ein" if m.group(1).lower() in ("ein", "eins")
                       else m.group(1)) + m.group(2), out)
        out = _sub_preserve(re.compile(r"\beine (millionen|milliarden)\b"),
                            lambda m: "eine " + m.group(1)[:-2], out)
        out = re.sub(r"\b(zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn)"
                     r" (Million|Milliarde)\b",
                     lambda m: f"{m.group(1)} {m.group(2)}en", out)
        if out == before:
            break
    return out


# ---------------------------------------------------------------- quiz / anki
def quiz(level: str = "A1", count: int = 10, seed: int | None = None) -> list[dict]:
    rng = random.Random(seed)
    items = []
    for _ in range(count):
        if level == "A1":
            n, kind = rng.randint(0, 100), rng.choice(["say", "parse"])
        elif level == "A2":
            n = rng.randint(0, 1000)
            kind = rng.choice(["say", "parse", "ordinal"])
            if kind == "ordinal":
                n = rng.randint(1, 31)
        else:  # B1
            kind = rng.choice(["say", "parse", "year", "price"])
            n = rng.randint(0, 999_999)
            if kind == "year":
                n = rng.randint(1100, 2099)
            if kind == "price":
                n = rng.randint(1, 9999)  # cents
        if kind == "say":
            q, a = f"{n} را به آلمانی بنویس", cardinal(n)
        elif kind == "parse":
            q, a = f"«{cardinal(n)}» یعنی چند؟", str(n)
        elif kind == "ordinal":
            q, a = f"عدد ترتیبی {n} به آلمانی؟", ordinal(n)
        elif kind == "year":
            q, a = f"سال {n} چطور خوانده می‌شود؟", year_word(n)
        else:
            amount = f"{n // 100},{n % 100:02d}"
            q, a = f"قیمت {amount} € را به آلمانی بگو", price_word(amount)
        items.append({"question": q, "answer": a, "kind": kind, "value": n})
    return items


def anki_cards() -> list[tuple[str, str, str]]:
    """(front, back, tags) — 0-100 both ways, ordinals 1-31, milestones."""
    cards = []
    for n in range(0, 101):
        cards.append((str(n), cardinal(n), "deutsch-numbers-fa cardinal"))
        cards.append((cardinal(n), str(n), "deutsch-numbers-fa parse"))
    for n in range(1, 32):
        cards.append((f"{n}. (ترتیبی)", ordinal(n), "deutsch-numbers-fa ordinal"))
    for n in (200, 500, 1000, 2000, 10000, 100000, 1000000):
        cards.append((str(n), cardinal(n), "deutsch-numbers-fa cardinal"))
    return cards


RULES = [
    ("DNM-01", "einsundzwanzig → einundzwanzig (eins کوتاه می‌شود)"),
    ("DNM-02", "zwanzigundeins → einundzwanzig (یکان قبل از دهگان)"),
    ("DNM-03", "sechszehn/sechszig → sechzehn/sechzig"),
    ("DNM-04", "siebenzehn/siebenzig → siebzehn/siebzig"),
    ("DNM-05", "dreizig → dreißig (dreissig = املای سوئیسی، هشدار)"),
    ("DNM-06", "ein und zwanzig / zwei hundert → سرهم، یک واژه"),
    ("DNM-07", "einte/dreite/achtte → erste/dritte/achte"),
    ("DNM-08", "عدد و واژهٔ داخل پرانتز نمی‌خوانند: 47 (siebenunddreißig)"),
    ("DNM-09", "einzehn/zweizehn/zweizig → elf/zwölf/zwanzig"),
    ("DNM-10", "zwei Million → zwei Millionen؛ eine Millionen → eine Million"),
    ("DNM-11", "zwanzigte → zwanzigste؛ dreizehnste → dreizehnte"),
]


# ----------------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="deutsch_numbers_fa",
        description="German number words for Persian speakers — generate, "
                    "parse, check, drill. Zero dependencies.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name, help_ in [("say", "number -> German cardinal"),
                        ("ordinal", "number -> German ordinal"),
                        ("breakdown", "number -> Persian explanation"),
                        ("year", "year -> how it is read aloud")]:
        p = sub.add_parser(name, help=help_)
        p.add_argument("n", type=int)
        p.add_argument("--json", action="store_true")
    p = sub.add_parser("parse", help="German number word -> number")
    p.add_argument("words", nargs="+")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("price", help="29,99 -> neunundzwanzig Euro ...")
    p.add_argument("amount")
    p.add_argument("--json", action="store_true")
    for name in ("check", "fix"):
        p = sub.add_parser(name, help=f"{name} German text")
        p.add_argument("text", nargs="*")
        p.add_argument("--file")
        p.add_argument("--json", action="store_true")
    p = sub.add_parser("quiz", help="seeded drill questions")
    p.add_argument("--level", default="A1", choices=["A1", "A2", "B1"])
    p.add_argument("--count", type=int, default=10)
    p.add_argument("--seed", type=int)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("anki", help="TSV deck to stdout or --out FILE")
    p.add_argument("--out")
    sub.add_parser("rules", help="list checker rules")
    args = parser.parse_args(argv)

    try:
        if args.cmd in ("say", "ordinal", "breakdown", "year"):
            fn = {"say": cardinal, "ordinal": ordinal,
                  "breakdown": breakdown_fa, "year": year_word}[args.cmd]
            result = fn(args.n)
            print(json.dumps({"n": args.n, "result": result},
                             ensure_ascii=False) if args.json else result)
        elif args.cmd == "parse":
            text = " ".join(args.words)
            value = parse(text)
            print(json.dumps({"text": text, "value": value},
                             ensure_ascii=False) if args.json else value)
        elif args.cmd == "price":
            result = price_word(args.amount)
            print(json.dumps({"amount": args.amount, "result": result},
                             ensure_ascii=False) if args.json else result)
        elif args.cmd in ("check", "fix"):
            text = (open(args.file, encoding="utf-8").read() if args.file
                    else " ".join(args.text) or sys.stdin.read())
            if args.cmd == "fix":
                fixed = fix(text)
                print(json.dumps({"fixed": fixed}, ensure_ascii=False)
                      if args.json else fixed)
                return 0
            findings = check(text)
            if args.json:
                print(json.dumps([asdict(f) for f in findings],
                                 ensure_ascii=False, indent=2))
            else:
                for f in findings:
                    mark = "✗" if f.severity == "error" else "⚠"
                    print(f"{mark} [{f.rule}] {f.found} → {f.suggestion}")
                    print(f"   {f.message}")
                if not findings:
                    print("✓ عددهای این متن درست‌اند.")
            return 1 if any(f.severity == "error" for f in findings) else 0
        elif args.cmd == "quiz":
            items = quiz(args.level, args.count, args.seed)
            if args.json:
                print(json.dumps(items, ensure_ascii=False, indent=2))
            else:
                for i, item in enumerate(items, 1):
                    print(f"{i}. {item['question']}")
                print("\nپاسخ‌ها:")
                for i, item in enumerate(items, 1):
                    print(f"{i}. {item['answer']}")
        elif args.cmd == "anki":
            lines = [f"{front}\t{back}\t{tags}"
                     for front, back, tags in anki_cards()]
            if args.out:
                open(args.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
                print(f"{len(lines)} cards -> {args.out}")
            else:
                print("\n".join(lines))
        elif args.cmd == "rules":
            for code, desc in RULES:
                print(f"{code}  {desc}")
    except (ValueError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
