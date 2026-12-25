# deutsch-numbers-fa — عددهای آلمانی برای فارسی‌زبان‌ها

فارسی می‌گوید «بیست و یک»؛ آلمانی برعکس می‌گوید: **einundzwanzig** —
اول یکان، بعد دهگان، همه در یک واژه. همین وارونگی، با چند استثنا
(sechzehn، siebzehn، dreißig، elf، zwölf)، جایی است که زبان‌آموز
فارسی‌زبان — و ایجنتی که به او درس می‌دهد — مدام می‌لغزد:
einsundzwanzig، zwanzigundeins، sechszig، ein und zwanzig.

این پروژه یک **اسکیل ایجنت + ابزار قطعی بدون وابستگی** است که واژهٔ
عدد آلمانی را می‌سازد، تجزیه می‌کند و در متن زبان‌آموز چک می‌کند و
ساختار هر عدد را به فارسی توضیح می‌دهد.

## چه کار می‌کند؟

- ساخت عدد اصلی ۰ تا ۹۹۹٬۹۹۹٬۹۹۹٬۹۹۹ و عدد ترتیبی ۱ تا ۹۹۹٬۹۹۹
- تجزیهٔ واژهٔ عدد آلمانی به رقم (اصلی و ترتیبی)
- چک متن با ۱۱ قاعده (DNM-01 تا DNM-11) و اصلاح خودکار فقط در
  موارد بی‌ابهام؛ ناهماهنگی رقم و واژه مثل `47 (siebenunddreißig)`
  گزارش می‌شود ولی خودکار بازنویسی نمی‌شود
- خواندن سال (1998 ← neunzehnhundertachtundneunzig) و قیمت
  (29,99 ← neunundzwanzig Euro neunundneunzig Cent)
- توضیح فارسی ساختار عدد، آزمون تمرینی سطح‌بندی‌شده (A1/A2/B1)
  و خروجی کارت آنکی (۲۴۰ کارت)

```bash
python3 skills/deutsch-numbers-fa/scripts/deutsch_numbers_fa.py say 47
python3 skills/deutsch-numbers-fa/scripts/deutsch_numbers_fa.py breakdown 47
python3 skills/deutsch-numbers-fa/scripts/deutsch_numbers_fa.py check --file text.txt
python3 -m unittest discover -s tests
```

نصب در Claude Code و Claude.ai و Cursor و بقیهٔ ایجنت‌ها در
[README انگلیسی](README.md) و `cursor/README.md` آمده است.

مجوز MIT — محمد عباسی · [almanibama.ir](https://almanibama.ir) ·
[mabbasi.ir](https://mabbasi.ir)
