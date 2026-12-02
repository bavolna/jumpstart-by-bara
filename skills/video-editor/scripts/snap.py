"""Dorovná hranice částí do skutečných pauz podle hlasitosti (aby střih nesekl slovo).

python snap.py zvuk.wav  zacatek-konec [zacatek-konec ...]
  zacatek = přibližný začátek prvního slova, konec = přibližný ZAČÁTEK posledního slova.
Začátek se posune na konec nejbližší pauzy (aspoň 0,08 s) před ním, konec do první pauzy (aspoň 0,18 s)
po posledním slově. Pauza = pod -48 dB (řečník, který ztišuje konce vět, je má na -35 až -43 dB).
Záporný konec = pauza nenalezena (řečník navazuje), dohledat ručně přes energie.py.
Pozor: konec v šumu místnosti (pozadí kolem -48 dB) nepozná. Začátek bere i pauzu do 0,4 s po
času slova (whisper ho dává pozdě); u krátkého prvního slova před pauzou („Jo. …") ho tak může
přeskočit -> první slova vždy ověř v tit.py. Konec bere pauzu až 0,25 s po začátku posledního slova
(kratší ticha jsou p/t/k); po velmi krátkém posledním slově („jo") může sjet do další věty -> ověř i poslední slova.
"""
import sys, wave
import numpy as np

TH, HOP = -48.0, 0.01


def db_track(path, a, b):
    with wave.open(path) as w:
        sr = w.getframerate()
        w.setpos(max(0, int(a * sr)))
        x = np.frombuffer(w.readframes(int((b - a) * sr)), dtype=np.int16).astype(float)
    h = int(sr * HOP)
    n = len(x) // h
    x = x[: n * h].reshape(n, h)
    return 20 * np.log10(np.sqrt((x ** 2).mean(axis=1)) / 32768 + 1e-9)


def quiet_runs(db, min_len):
    runs, i = [], 0
    while i < len(db):
        if db[i] < TH:
            j = i
            while j < len(db) and db[j] < TH:
                j += 1
            if (j - i) * HOP >= min_len:
                runs.append((i * HOP, j * HOP))
            i = j
        else:
            i += 1
    return runs


def snap_start(path, t):
    a = max(0.0, t - 1.5)
    runs = [r for r in quiet_runs(db_track(path, a, t + 0.4), 0.08) if r[1] <= t - a + 0.4]
    if not runs:
        return t - 0.05
    s, e = runs[-1]
    return round(a + e - 0.04, 2)


def snap_end(path, t):
    # konec: první pauza aspoň 0,18 s (kratší ticha jsou souhlásky p/t/k uvnitř slova),
    # která začíná nejdřív 0,25 s po začátku posledního slova a do 1,4 s.
    # Když není, řečník navazuje bez pauzy -> vrátí záporné číslo = zkontrolovat ručně (přepis výřezů).
    db = db_track(path, t, t + 3.0)
    for s, e in quiet_runs(db, 0.18):
        if 0.25 <= s <= 1.4:
            return round(t + s + 0.06, 2)
    return -round(t, 2)


if __name__ == "__main__":
    wav = sys.argv[1]
    out = []
    for rng in sys.argv[2:]:
        a, b = map(float, rng.split("-"))
        out.append([snap_start(wav, a), snap_end(wav, b)])
    print(out)
