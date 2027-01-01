#!/usr/bin/env python3
# غلام: بازتولید assets/benchmark.svg از سنجش روزانهٔ ۲۰۲۷-۰۱-۰۱
# (notes/bench/bench20270101.py) با همان سبک و مقیاس لگاریتمی پیشین.
import math

# (label, taraz_s, octave_s) — میانه‌ها؛ fft با ۱۵ تکرار تا پایداری FFTW
ROWS = [
    ("General loop 1M (s=s+mod(i,7))", 0.1686, 3.2536),
    ("Sort 1M", 0.0150, 0.2284),
    ("Matrix multiply 500x500", 0.0156, 0.0851),
    ("Linear solve 1000x1000", 0.2252, 0.2397),
    ("FFT2 1024x1024", 0.0130, 0.0044),
    ("FFT 1M points", 0.0423, 0.0076),
]
X1 = 480.0          # x of 1x
PX = 105.0          # px per decade
FONT = "Segoe UI,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,Consolas,monospace"

out = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="980" height="440" '
    'viewBox="0 0 980 440" role="img" '
    'aria-label="Taraz speed versus GNU Octave 8.4, log scale">',
    "<title>Taraz vs GNU Octave 8.4</title>",
    '<rect width="980" height="440" rx="16" fill="#0d1117"/>',
    f'<text x="34" y="46" font-family="{FONT}" font-size="24" '
    'font-weight="700" fill="#f0f6fc">Speed vs GNU Octave 8.4: higher is '
    "faster (log scale)</text>",
    f'<text x="34" y="74" font-family="{FONT}" font-size="15" '
    'fill="#b6c2cf">Same scripts, median runs, measured 2027-01-01. '
    "Label: ratio, then Taraz vs Octave seconds. Method: BENCHMARK-fa.md</text>",
]
for decade, label in [(-1, "0.1x"), (0, "1x"), (1, "10x"), (2, "100x")]:
    x = X1 + PX * decade
    stroke = "#f59e0b" if decade == 0 else "#2a333d"
    dash = ' stroke-dasharray="5 4"' if decade == 0 else ""
    out.append(f'<line x1="{x:.0f}" y1="94" x2="{x:.0f}" y2="382" '
               f'stroke="{stroke}"{dash}/>')
    out.append(f'<text x="{x:.0f}" y="406" text-anchor="middle" '
               f'font-family="{MONO}" font-size="14" fill="#b6c2cf">{label}</text>')

y = 112
for label, taraz, octave in ROWS:
    ratio = octave / taraz
    w = PX * math.log10(ratio)
    color = "#2dd4bf" if ratio >= 1 else "#f87171"
    x = X1 if w >= 0 else X1 + w
    out.append(f'<text x="330" y="{y + 19}" text-anchor="end" '
               f'font-family="{FONT}" font-size="16" fill="#e6edf3">{label}</text>')
    out.append(f'<rect x="{x:.1f}" y="{y}" width="{max(abs(w), 4.0):.1f}" '
               f'height="26" rx="5" fill="{color}"/>')
    lx = X1 + w + 10 if w >= 0 else X1 + 10
    out.append(f'<text x="{lx:.1f}" y="{y + 19}" font-family="{MONO}" '
               f'font-size="14" font-weight="700" fill="#f0f6fc">'
               f"{ratio:.2g}x ({taraz:.3g} vs {octave:.3g} s)</text>")
    y += 48

out.append("</svg>")
with open("assets/benchmark.svg", "w") as f:
    f.write("\n".join(out) + "\n")
print("wrote assets/benchmark.svg")
