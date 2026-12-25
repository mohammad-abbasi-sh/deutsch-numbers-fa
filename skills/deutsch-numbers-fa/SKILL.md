---
name: deutsch-numbers-fa
description: German number words for Persian speakers — build and parse cardinals and ordinals deterministically (einundzwanzig, not zwanzigundeins), check learner text for number mistakes, read years and prices aloud, explain the unit-before-ten rule in Persian, drill with quizzes and export Anki cards. Use whenever German numbers, prices, years, dates or ordinals come up for a Persian-speaking learner.
license: MIT
---

# German numbers for Persian speakers — build them, never guess them

Persian says «بیست و یک» (twenty-and-one). German says the opposite:
**einundzwanzig** — unit first, then *und*, then the ten, all in one word.
Every number under a million is a single word, and the exceptions are
exactly where learners (and agents) slip: *sechzehn/sechzig* (not
*sechszehn/sechszig*), *siebzehn/siebzig*, *dreißig* (not *dreizig*),
*elf/zwölf/zwanzig* as whole words, ordinals *erste/dritte/achte*.

This skill makes number words **deterministic**: a zero-dependency Python
engine generates, parses and checks them, with every explanation in Persian.

## Rules for the agent

1. **Never build a German number word from memory.** Run the bundled tool
   (pure stdlib, no downloads, no API):
   ```bash
   python3 scripts/deutsch_numbers_fa.py say 47          # siebenundvierzig
   python3 scripts/deutsch_numbers_fa.py parse siebenundvierzig   # 47
   python3 scripts/deutsch_numbers_fa.py ordinal 21      # einundzwanzigste
   python3 scripts/deutsch_numbers_fa.py breakdown 47    # Persian explanation
   python3 scripts/deutsch_numbers_fa.py year 1998       # neunzehnhundert…
   python3 scripts/deutsch_numbers_fa.py price 29,99     # … Euro … Cent
   ```
2. **Check learner text before correcting it by feel:**
   ```bash
   python3 scripts/deutsch_numbers_fa.py check --file text.txt   # exit 1 = errors
   python3 scripts/deutsch_numbers_fa.py fix --file text.txt
   ```
   Rules DNM-01…DNM-11 (see `references/rules.md`). `fix` only applies
   unambiguous corrections; a digit/word mismatch like
   `47 (siebenunddreißig)` is reported, never silently rewritten — ask
   which side is the real value.
3. **Explain in Persian, with the reversal named.** Use `breakdown`:
   ۴۷ = *sieben + und + vierzig* — «آلمانی یکان را قبل از دهگان می‌گوید،
   برعکس فارسی». One German word per line in chat replies; do not bury it
   mid-sentence in Persian text.
4. **Ordinals are stems.** `ordinal` returns *erste, einundzwanzigste*;
   case/gender endings go on top (*der erste Tag, am ersten Mai*).
   2–19 take **-te** (*dreizehnte*), 20+ take **-ste** (*zwanzigste*).
5. **Million/Milliarde are nouns:** *eine Million*, *zwei Millionen* —
   capitalised, pluralised, and the rest of the number follows as its own
   word. Everything below a million is one word.
6. **Drill, don't just tell:** `quiz --level A1|A2|B1 --seed N` for seeded
   practice (say/parse/ordinal/year/price), `anki` for a 240-card TSV deck
   (0–100 both directions, ordinals 1–31, milestones).
7. **Prices and years have their own reading:** `price 29,99` →
   *neunundzwanzig Euro neunundneunzig Cent*; `year 1998` →
   *neunzehnhundertachtundneunzig*, but 2026 → *zweitausendsechsundzwanzig*.

## Scope and honesty

- Cardinals 0–999,999,999,999; ordinals 1–999,999. Parsing accepts
  cardinals and ordinals, *minus …*, *eine Million …*, any case.
- The checker is conservative: it flags only forms that are unambiguously
  wrong (plus two labelled warnings: Swiss *dreissig*, dated *siebente*).
  A clean check means "no known number-word mistake", not "perfect German".
- No prices of any course or product belong in learner-facing output
  generated with this skill; numbers here are language, not offers.

See `references/rules.md` for the full rule table and
`references/examples.md` for worked examples.
