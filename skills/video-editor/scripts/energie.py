"""Hlasitost a ZCR po krocích v rozsahu (hledání místa střihu bez pauzy):
python energie.py <zvuk.wav|video.mp4> od do [krok_ms]      krok výchozí 20 ms; na hranici slova 5–10 ms

ZCR = podíl průchodů nulou: vysoké (nad ~0,25) = šum souhlásky (s, š, přídech „t“) nebo šum místnosti v tichu,
nízké = znělá hláska. Okluze „t“ uvnitř slova vypadá jako krátké ticho (30–80 ms) mezi hláskami téhož slova.
"""
import os, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nastaveni import FFMPEG

path, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
krok = float(sys.argv[4]) / 1000 if len(sys.argv) > 4 else 0.02
raw = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", path, "-vn", "-ac", "1", "-ar", "16000",
                      "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float)
hop = int(16000 * krok)
for i in range(0, len(x) - hop, hop):
    fr = x[i:i + hop]
    db = 20 * np.log10(np.sqrt(np.mean(fr ** 2)) / 32768 + 1e-9)
    zcr = np.mean(np.diff(np.signbit(fr)))
    print(f"{a + i / 16000:8.3f} {db:6.1f}  ZCR {zcr:4.2f} {'#' * max(0, int((db + 60) / 2))}")
