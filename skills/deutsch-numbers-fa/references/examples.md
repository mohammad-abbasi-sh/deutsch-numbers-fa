# Worked examples

## Say / parse / ordinal

```bash
$ python3 scripts/deutsch_numbers_fa.py say 47
siebenundvierzig
$ python3 scripts/deutsch_numbers_fa.py parse siebenundvierzig
47
$ python3 scripts/deutsch_numbers_fa.py ordinal 21
einundzwanzigste
$ python3 scripts/deutsch_numbers_fa.py say 1234567
eine Million zweihundertvierunddreißigtausendfünfhundertsiebenundsechzig
```

## Breakdown (Persian explanation)

```bash
$ python3 scripts/deutsch_numbers_fa.py breakdown 47
۴۷ = siebenundvierzig ← sieben + und + vierzig؛ آلمانی یکان را قبل از دهگان می‌گوید، برعکس فارسی («بیست و یک» در برابر einundzwanzig)
```

## Check / fix learner text

```bash
$ python3 scripts/deutsch_numbers_fa.py check "ich bin einsundzwanzig, das kostet sechszig euro"
✗ [DNM-01] einsundzwanzig → einundzwanzig
✗ [DNM-03] sechszig → sechzig
$ python3 scripts/deutsch_numbers_fa.py fix "ich bin einsundzwanzig, das kostet sechszig euro"
ich bin einundzwanzig, das kostet sechzig euro
```

A digit/word mismatch is reported but never auto-fixed — the tool cannot
know whether `47 (siebenunddreißig)` should become 47 or 37.

## Year / price / quiz / Anki

```bash
$ python3 scripts/deutsch_numbers_fa.py year 1998
neunzehnhundertachtundneunzig
$ python3 scripts/deutsch_numbers_fa.py price 29,99
neunundzwanzig Euro neunundneunzig Cent
$ python3 scripts/deutsch_numbers_fa.py quiz --level A2 --count 5 --seed 42
$ python3 scripts/deutsch_numbers_fa.py anki --out deutsch-numbers.tsv   # 240 cards
```
