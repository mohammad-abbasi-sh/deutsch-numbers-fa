# deutsch-numbers-fa — German number words for Persian speakers

Persian says «بیست و یک» — twenty-and-one. German says the opposite:
**einundzwanzig**, unit first, one word. That reversal, plus a handful of
exceptions (*sechzehn, siebzehn, dreißig, elf, zwölf*), is where
Persian-speaking learners — and the agents tutoring them — reliably slip:
*einsundzwanzig, zwanzigundeins, sechszig, ein und zwanzig*.

This is an **Agent Skill + deterministic zero-dependency tool** that builds,
parses and checks German number words instead of guessing them, and explains
every construction in Persian. Fifth pillar after
[deutsch-fa](https://github.com/mohammad-abbasi-sh/deutsch-fa) (nouns),
[deutsch-verbs-fa](https://github.com/mohammad-abbasi-sh/deutsch-verbs-fa),
[deutsch-word-order-fa](https://github.com/mohammad-abbasi-sh/deutsch-word-order-fa)
and [deutsch-prepositions-fa](https://github.com/mohammad-abbasi-sh/deutsch-prepositions-fa):
the number itself.

## Before / after

```text
Learner:  ich bin einsundzwanzig und das kostet sechszig euro
Checker:  ✗ [DNM-01] einsundzwanzig → einundzwanzig
          ✗ [DNM-03] sechszig → sechzig
Fixed:    ich bin einundzwanzig und das kostet sechzig euro

$ deutsch_numbers_fa.py breakdown 47
۴۷ = siebenundvierzig ← sieben + und + vierzig؛ آلمانی یکان را قبل از دهگان
می‌گوید، برعکس فارسی («بیست و یک» در برابر einundzwanzig)
```

## What it does

- **Generate** cardinals 0–999,999,999,999 and ordinals 1–999,999
  (*erste, dritte, einundzwanzigste*), incl. *eine Million / zwei Millionen*.
- **Parse** German number words back to integers (cardinals and ordinals).
  Round-trip verified exhaustively in the test suite for 0–20,000
  (cardinals) and 1–5,000 (ordinals), plus spot checks to 999,999,999,999.
- **Check** learner text with 11 rules (DNM-01…DNM-11): *eins* not shortened,
  Persian word order, *sechs-/sieben-* not shortened, *dreizig*, split
  compounds, irregular ordinals, digit/word mismatches like
  `47 (siebenunddreißig)`, invented *einzehn/zweizig*, *zwei Million*,
  wrong ordinal suffix. `fix` applies only unambiguous corrections —
  a mismatch is reported, never silently rewritten.
- **Read aloud** years (*1998 → neunzehnhundertachtundneunzig*,
  *2026 → zweitausendsechsundzwanzig*) and prices
  (*29,99 → neunundzwanzig Euro neunundneunzig Cent*).
- **Explain in Persian** (`breakdown`), **drill** with seeded quizzes
  (A1/A2/B1: say, parse, ordinal, year, price) and **export Anki** cards
  (240-card TSV: 0–100 both directions, ordinals 1–31, milestones).

Pure Python stdlib. No downloads, no API, no dependencies.

```bash
python3 skills/deutsch-numbers-fa/scripts/deutsch_numbers_fa.py say 47
python3 skills/deutsch-numbers-fa/scripts/deutsch_numbers_fa.py check --file text.txt
python3 -m unittest discover -s tests    # 28 tests
```

## Install

**Claude Code** — copy the skill folder into your skills directory:

```bash
git clone https://github.com/mohammad-abbasi-sh/deutsch-numbers-fa
cp -r deutsch-numbers-fa/skills/deutsch-numbers-fa ~/.claude/skills/
```

**Claude.ai / desktop** — upload the skill zip (Settings → Skills →
Upload): build it with
`cd skills && zip -r ../deutsch-numbers-fa-skill.zip deutsch-numbers-fa`,
or use the prebuilt zip from the repo's `dist/` if present locally.

**Cursor** — copy `cursor/deutsch-numbers-fa.mdc` into `.muse/rules/`
in your project. **Windsurf / Cline / Continue** — see `cursor/README.md`
for the same rules in each tool's format.

## Why this exists (the gap)

Number-word *libraries* exist (e.g. zahlwort2num parses German words;
num2words generates them, English-first), locale skills format digits
(1.234,56 €), listening apps drill spoken numbers, and Persian teaching
sites print static 0–100 tables. None of them is an agent skill that
generates **and** parses **and** checks a learner's written number words
deterministically, with Persian explanations, quizzes and Anki export.
That is the gap this fills — the audit/teaching layer, not another
converter.

## Roadmap

- Clock time (*halb drei, Viertel vor acht*) and fractions (*ein Drittel*).
- Declined ordinals in context (*am ersten Mai, des dritten Tages*).
- An MCP server wrapper is intentionally not shipped in v1; the CLI's
  `--json` output is the integration surface for now.

## License

MIT © Mohammad Abbasi — [almanibama.ir](https://almanibama.ir) ·
[mabbasi.ir](https://mabbasi.ir)
