"""Hranice částí ověřené zvukem, ne časem z přepisu: python hranice.py spec.json

Build (reel.py) ji dělá sám: POZOR vypíše a celé hlášení uloží do <name>.hranice.txt vedle videa.
Začátek i konec každé části ve zdroji (už dorovnané do ticha) by měl ležet v pauze aspoň 0,18 s pod prahem
ticha ze stylu (strih.ticho_db). Kratší „pauza“ je buď okluze souhlásky uvnitř slova (reel začínal zbytkem
„-tranu“ z „Na druhou stranu“: střih padl do 30 ms ticha v „st“; „konkrét|ně“: 70 ms v „t“), nebo řečník
navazuje bez pauzy. Z délky pauzy se to rozlišit nedá (správný spoj „konkrétně | Máte“ má pauzu jen 30 ms),
proto POZOR = ověř: hlasitost a ZCR po 10 ms (vysoké ZCR = šum souhlásky nebo přídech „t“, nízké = znělá hláska;
hlasité úseky s nízkým ZCR = slabiky) a přepis úseku samotného i s 1 s kontextu z druhé strany hranice.
Přepis sám to nerozhodne: zbytek slova u kraje whisper spolkne („-tranu“ přepíše jako „jako máma…“) a useknuté
slovo doplní („konkrét“ jako „konkrétně“). Okna pod 1 s a prompt vedou k vymýšlení, proto 3 s bez promptu.
"""
import json, os, subprocess, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nastaveni import FFMPEG, JAZYK, WHISPER, WMODEL

MIN_PAUZA = 0.18   # s; kratší ticho bývá souhláska uvnitř slova (p/t/k)


def profil(src, a, b):
    """dB a ZCR (podíl průchodů nulou) po 10 ms ve zdroji [a, b]."""
    raw = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-vn", "-ac", "1",
                          "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) / 32768
    n = len(x) // 160
    fr = x[:n * 160].reshape(n, 160)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-9)
    zcr = (np.diff(np.signbit(fr), axis=1)).mean(axis=1)
    return db, zcr


def pauza(db, i, prah):
    """Délka ticha (s), ve kterém leží snímek i; 0 = snímek je v řeči."""
    if not 0 <= i < len(db) or db[i] >= prah:
        return 0.0
    l, r = i, i
    while l > 0 and db[l - 1] < prah:
        l -= 1
    while r + 1 < len(db) and db[r + 1] < prah:
        r += 1
    return (r - l + 1) / 100


def _prepisy(src, okna):
    """Přepis oken zdroje [(a, b)] jedním whisperem, bez promptu."""
    if not okna:
        return []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        args = []
        for k, (a, b) in enumerate(okna):
            subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{max(0, a):.3f}", "-to", f"{b:.3f}", "-i", src, "-vn", "-ac", "1",
                            "-ar", "16000", os.path.join(tmp, f"h{k}.wav")], check=True)
            args += ["-f", os.path.join(tmp, f"h{k}.wav"), "-of", os.path.join(tmp, f"h{k}")]
        subprocess.run([WHISPER, "-m", WMODEL, "-l", JAZYK, "-fa", "-bs", "5", "-otxt", "-np", *args], capture_output=True)
        out = []
        for k in range(len(okna)):
            p = os.path.join(tmp, f"h{k}.txt")
            out.append(" ".join(open(p, encoding="utf-8", errors="replace").read().split()) if os.path.exists(p) else "(nepřepsáno)")
    return out


def kontrola(src, casti, prah=-44.0):
    """casti = [(začátek, konec)] ve zdroji, jak je build opravdu stříhá; prah = ticho v dB (styl strih.ticho_db).
    Vrací (hranice, řádky hlášení)."""
    hranice, pozor = [], []
    for n, (a, e) in enumerate(casti, 1):
        o0 = max(0.0, a - 1.0)
        db, zcr = profil(src, o0, e + 1.0)
        for kde, t in (("začátek", a), ("konec", e)):
            i = int(round((t - o0) * 100))
            p = pauza(db, i, prah)
            h = {"cast": n, "kde": kde, "zdroj": round(t, 2), "pauza_s": round(p, 2), "pozor": p < MIN_PAUZA}
            hranice.append(h)
            if h["pozor"]:
                pozor.append((h, db[max(0, i - 25):i + 26], zcr[max(0, i - 25):i + 26], (max(0, i - 25) - i) / 100, prah))
    okna = []
    for h, *_ in pozor:  # úsek samotný (jak ho uslyší divák) a s 1 s kontextu z druhé strany hranice
        t = h["zdroj"]
        okna += [(t, t + 3.0), (t - 1.0, t + 3.0)] if h["kde"] == "začátek" else [(t - 3.0, t), (t - 3.0, t + 1.0)]
    prep = _prepisy(src, okna)
    hl = []
    for k, (h, db, zcr, od, prah) in enumerate(pozor):
        h["prepis_samotny"], h["prepis_s_kontextem"] = prep[2 * k], prep[2 * k + 1]
        hl.append(f"POZOR hranice: část {h['cast']} {h['kde']} {h['zdroj']:.2f} má pauzu jen {h['pauza_s']:.2f} s "
                  "(uvnitř slova, nebo řečník navazuje): ověř")
        hl.append(f"    samotný úsek: {h['prepis_samotny']}")
        hl.append(f"    s 1 s {'před' if h['kde'] == 'začátek' else 'za'} hranicí: {h['prepis_s_kontextem']}")
        for j, (d, z) in enumerate(zip(db, zcr)):
            t = h["zdroj"] + od + j / 100
            hl.append(f"    {t:9.2f} {d:6.1f} dB  ZCR {z:4.2f} {'#' * max(0, int((d + 60) / 2))}{'  <- střih' if abs(t - h['zdroj']) < 0.005 else ''}"
                      f"{'' if d >= prah else '  ticho'}")
    return hranice, hl


if __name__ == "__main__":
    import reel
    sp = json.load(open(sys.argv[1], encoding="utf-8-sig"))
    sp["src"] = os.path.abspath(sp["src"])
    roz = reel.rozlozeni(sp)
    _, _, casti = reel.plan(sp, reel.nacti_styl(sp, roz), roz)
    hranice, hl = kontrola(sp["src"], casti, reel.nacti_styl(sp, roz)["strih"]["ticho_db"])
    for h in hranice:
        print(f"část {h['cast']} {h['kde']:8} {h['zdroj']:9.2f}  pauza {h['pauza_s']:.2f} s{'  POZOR' if h['pozor'] else ''}")
    print("\n".join(hl))
