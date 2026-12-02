"""Přesné časy titulků podle zvuku hotového reelu. Build (reel.py) je dělá vždy před renderem.

Časy slov z whisperu přes celý reel ujíždějí (v praxi až o 3 s) a slova se slepí do řádku
s nulovou délkou, který se vůbec neukáže. Proto: zvuk reelu rozdělit v pauzách (práh = 95. percentil − 25 dB,
okna nejvýš 4 s), každé okno přepsat zvlášť, slova spárovat (difflib) s opravenými titulky a časy přenést.
Okna, kde whisper časy pokazil (slovo přes 1,2 s, aspoň 30 % slov pod 0,06 s), se neberou; jejich slova se rozloží
podle slabik po snímcích řeči. Začátek slova v pauze nebo v doznívání předchozího slova se posune na nástup řeči.
Mění jen časy slov, ne text ani řádky (čísla řádků pro oprav.py zůstanou).

Kontrola ručně: python casy.py <reel.mp4|zvuk.wav> <titulky.json> [od do]   úseky řeči vedle řádků titulků
"""
import copy, difflib, hashlib, json, os, re, subprocess, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nastaveni import FFMPEG, JAZYK, WHISPER, WMODEL, prompt_arg

MAX_OKNO = 4.0      # s, delší běh řeči se rozdělí v nejtišším místě
KRATKY_RADEK = 0.35  # s, kratší řádek by jen blikl -> sloučit se sousedem


def hlasitost(src):
    """dB po 10 ms (zvuk 16 kHz mono z videa i wavu)."""
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) / 32768
    return np.array([20 * np.log10(np.sqrt((x[i:i + 160] ** 2).mean()) + 1e-9) for i in range(0, len(x) - 160, 160)])


def behy(db, prah, min_pauza=0.12):
    """Úseky řeči (s): snímky nad prahem, pauzy kratší než min_pauza se přeskočí."""
    rec = db > prah
    k = int(min_pauza * 100)
    out, i = [], 0
    while i < len(rec):
        if rec[i]:
            j = i
            while j < len(rec) and (rec[j] or (j + k < len(rec) and rec[j:j + k].any())):
                j += 1
            out.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    return [(a, b) for a, b in out if b - a > 0.08]


def _okna(db, b):
    def rozdel(a, e):
        """Dlouhý běh řeči rozdělit v nejdelším tichém místě (pod 20. percentilem) uprostřed běhu."""
        if e - a <= MAX_OKNO:
            return [(a, e)]
        fa, fe = int(a * 100), int(e * 100)
        seg = db[fa:fe]
        thr = np.percentile(seg, 20)
        lo, hi = int(len(seg) * 0.25), int(len(seg) * 0.75)
        best, run, start, bi = 0, 0, 0, (lo + hi) // 2
        for i in range(lo, hi):
            if seg[i] <= thr:
                run = run + 1 if run else 1
                if run == 1:
                    start = i
                if run > best:
                    best, bi = run, start + run // 2
            else:
                run = 0
        m = (fa + bi) / 100
        return rozdel(a, m) + rozdel(m, e)

    okna = []
    for a, e in [r for a, e in b for r in rozdel(a, e)]:
        if okna and e - okna[-1][0] <= MAX_OKNO and (okna[-1][1] - okna[-1][0] < 1.2 or e - a < 1.2):
            okna[-1][1] = e
        else:
            okna.append([a, e])
    hr = []
    for i, (a, e) in enumerate(okna):  # hranice oken uprostřed pauz
        za = (okna[i - 1][1] + a) / 2 if i else max(0, a - 0.15)
        ko = (e + okna[i + 1][0]) / 2 if i + 1 < len(okna) else e + 0.3
        hr.append((za, ko))
    return hr


def _prepis_oken(wav, hr, prompt, cache_dir):
    """Slova každého okna (časy v reelu). Cache podle obsahu zvuku a promptu (verze bez háčku ji sdílí)."""
    import reel
    klic = f"{prompt}|okna {hr}|whisper -fa -bs 5|v1"  # jiná okna nebo parametry = nová cache
    h = hashlib.md5(open(wav, "rb").read() + klic.encode("utf-8")).hexdigest()[:16]
    cache = os.path.join(cache_dir, h + ".json") if cache_dir else None
    if cache and os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        slova = _whisper_oken(wav, hr, prompt, tmp, reel)
    if cache:
        os.makedirs(cache_dir, exist_ok=True)
        json.dump(slova, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    return slova


def _whisper_oken(wav, hr, prompt, tmp, reel):
    for k, (za, ko) in enumerate(hr):
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{za:.3f}", "-to", f"{ko:.3f}", "-i", wav, "-vn", "-ac", "1",
                        "-ar", "16000", os.path.join(tmp, f"o{k}.wav")], check=True)
    for d in range(0, len(hr), 25):  # jeden whisper na víc oken (model se načte jednou), výsledek stejný
        args = [a for k in range(d, min(d + 25, len(hr))) for a in ("-f", os.path.join(tmp, f"o{k}.wav"), "-of", os.path.join(tmp, f"o{k}"))]
        subprocess.run([WHISPER, "-m", WMODEL, "-l", JAZYK, "-fa", "-bs", "5", "--prompt", prompt_arg(prompt), "-ojf", "-np", *args],
                       capture_output=True)
    slova = []
    for k, (za, ko) in enumerate(hr):
        j = os.path.join(tmp, f"o{k}.json")
        if not os.path.exists(j):
            sys.exit(f"Whisper nepřepsal okno {za:.2f}–{ko:.2f} s ({wav})")
        segs, _ = reel.load_segments(j, 0)
        ws = [w for s in segs for w in reel.seg_words(s, 0)]
        if re.search(r"[Tt]itulky\s+(vytvořil|vyrobil|připravil|udělal|přeložil)", " ".join(w["w"] for w in ws)):
            ws = []  # whisper si u ticha vymýšlí („Titulky vytvořil …“)
        slova.append([{"w": w["w"], "s": za + max(0.0, w["s"]), "e": za + min(ko - za, w["e"])} for w in ws])
    return slova


def norm(t):
    return re.sub(r"[^\wáčďéěíňóřšťúůýž]", "", t.lower())


def precasuj(wav, chunks, prompt, cache_dir=None):
    """Časy slov v chunks (titulky.json) podle zvuku wav (= zvuk hotového reelu). Mění chunks na místě, vrací hlášení."""
    db = hlasitost(wav)
    prah = float(np.percentile(db, 95)) - 25  # práh řeči relativně k hlasitosti (wav před loudnormem i hotové mp4)
    b = behy(db, prah)
    hr = _okna(db, b)
    po_oknech = _prepis_oken(wav, hr, prompt, cache_dir)
    hl = [f"okno {za:6.2f}-{ko:6.2f}: {' '.join(w['w'] for w in ws)}" for (za, ko), ws in zip(hr, po_oknech)]
    slova = [dict(w, okno=k) for k, ws in enumerate(po_oknech) for w in ws]
    fw = [w for ch in chunks for w in ch["words"]]
    if not fw:
        return hl
    sm = difflib.SequenceMatcher(None, [norm(w["w"]) for w in fw], [norm(w["w"]) for w in slova], autojunk=False)
    spatna = set()  # okna, kde whisper časy pokazil (slovo přes celý běh, hromada nulových slov)
    for k in range(len(hr)):
        d = [w["e"] - w["s"] for w in slova if w["okno"] == k]
        if d and (max(d) > 1.2 or sum(x < 0.06 for x in d) >= 0.3 * len(d)):
            spatna.add(k)
    kotvy = {}
    for a_, bb, size in sm.get_matching_blocks():
        for j in range(size):
            s_ = slova[bb + j]
            if s_["okno"] not in spatna and 0.05 <= s_["e"] - s_["s"] <= 1.2:
                kotvy[a_ + j] = (s_["s"], s_["e"])
    hl.append(f"okna se špatnými časy: {sorted(spatna)}; kotvy {len(kotvy)}/{len(fw)}")
    if len(kotvy) < 0.6 * len(fw):  # zbytek se jen rozloží po slabikách: zkontroluj titulky proti řeči (casy.py <mp4>)
        hl.append(f"POZOR přesné časy: spárováno jen {len(kotvy)} z {len(fw)} slov, ostatní rozložena po slabikách")
    rec = db >= prah
    vah = lambda w: len(re.findall(r"[aeiouyáéíóúůýě]", w.lower())) + 0.5
    hit = dict(kotvy)

    def rozloz(idx, ta, tb):
        """Slova bez kotvy rozložit po řeči (snímky nad prahem) mezi ta a tb podle počtu slabik."""
        for a_, e_ in b:  # ta na samém konci běhu (doznívá předchozí slovo): začít až dalším během
            if a_ <= ta <= e_ and e_ - ta < 0.2:
                nx = next((a2 for a2, e2 in b if a2 > e_), None)
                if nx is not None and nx < tb:
                    ta = nx
                break
        fa, fb = int(ta * 100), max(int(tb * 100), int(ta * 100) + 1)
        fr = [f for f in range(fa, min(fb, len(rec))) if rec[f]]
        if len(fr) < 3 * len(idx):
            fr = list(range(fa, fb))
        W = [vah(fw[k]["w"]) for k in idx]
        S, acc = sum(W), 0
        for k, wv in zip(idx, W):
            si = min(int(acc / S * len(fr)), len(fr) - 1)
            acc += wv
            ei = min(max(si, int(acc / S * len(fr)) - 1), len(fr) - 1)
            hit[k] = (fr[si] / 100, (fr[ei] + 1) / 100)

    i = 0
    while i < len(fw):
        if i in hit:
            i += 1
            continue
        j = i
        while j < len(fw) and j not in hit:
            j += 1
        ta = hit[i - 1][1] if i else 0.0
        tb = hit[j][0] if j < len(fw) else len(db) / 100
        rozloz(list(range(i, j)), ta, tb)
        hl.append(f"rozloženo: {' '.join(fw[k]['w'] for k in range(i, j))} {ta:.2f}-{tb:.2f}")
        i = j
    stare = [(ch["words"][0]["t0"], " ".join(w["w"] for w in ch["words"])) for ch in chunks]
    for k, w in enumerate(fw):
        w["t0"], w["t1"] = round(hit[k][0], 3), round(max(hit[k][1], hit[k][0] + 0.05), 3)
    # začátek slova v tichu (whisper dává první slovo okna na začátek okna) posunout na nástup řeči
    for k, w in enumerate(fw):
        uvnitr = next(((a, e) for a, e in b if a - 0.03 <= w["t0"] <= e), None)
        if uvnitr and not (k and uvnitr[1] - w["t0"] < 0.12 and fw[k - 1]["t0"] >= uvnitr[0] - 0.03):
            continue  # začíná v řeči (ne ve zbytku běhu předchozího slova): nechat
        dalsi = next((a for a, e in b if a > w["t0"]), None)
        if dalsi is not None and dalsi - w["t0"] <= 1.0:  # i když další slovo leží taky v pauze: posunou se za ním
            w["t0"] = round(dalsi, 3)
            w["t1"] = round(max(w["t1"], w["t0"] + 0.08), 3)
    for k in range(1, len(fw)):
        if fw[k]["t0"] < fw[k - 1]["t0"] + 0.08:
            fw[k]["t0"] = round(fw[k - 1]["t0"] + 0.08, 3)
        fw[k]["t1"] = max(fw[k]["t1"], round(fw[k]["t0"] + 0.08, 3))
        if fw[k]["t0"] < fw[k - 1]["t1"]:
            fw[k - 1]["t1"] = fw[k]["t0"]
    for (t, txt), ch in zip(stare, chunks):
        d = ch["words"][0]["t0"] - t
        hl.append(f"{'!' if abs(d) > 0.25 else ' '} {t:6.2f} -> {ch['words'][0]['t0']:6.2f} ({d:+.2f}) {txt}")
    return hl


def sloucit_kratke(chunks, max_znaku):
    """Řádky kratší než 0,35 s (blikly by) sloučit se sousedem, když se vejdou; nikdy přes konec věty.
    Jen pro zobrazení: titulky.json (a čísla řádků pro oprav.py) zůstávají. Vrací (řádky, hlášení)."""
    c = copy.deepcopy(chunks)
    txt = lambda ws: " ".join(w["w"] for w in ws)
    hl, i = [], 0
    while i < len(c):
        ws = c[i]["words"]
        konec = c[i + 1]["words"][0]["t0"] if i + 1 < len(c) else ws[-1]["t1"] + 0.6
        if konec - ws[0]["t0"] < KRATKY_RADEK and len(ws) <= 3:
            for j in (i - 1, i + 1):
                if not 0 <= j < len(c):
                    continue
                pred = c[j]["words"] if j < i else ws
                if pred[-1]["w"].endswith((".", "?", "!")):
                    continue
                m = c[j]["words"] + ws if j < i else ws + c[j]["words"]
                if len(txt(m)) <= max_znaku + 3 and len(m) <= 4:
                    hl.append(f"sloučeno: „{txt(ws)}“ + „{txt(c[j]['words'])}“")
                    c[min(i, j)]["words"] = m
                    c.pop(max(i, j))
                    i = max(0, min(i, j) - 1)
                    break
            else:
                d = konec - ws[0]["t0"]  # 0,2–0,35 s se ve schválených reelech osvědčilo; pod 0,15 s skoro není vidět
                hl.append(f"{'POZOR k' if d < 0.15 else 'k'}rátký řádek nejde sloučit: „{txt(ws)}“ ({d:.2f} s)"
                          + (": přesuň slovo k sousednímu řádku (oprav.py)" if d < 0.15 else ""))
                i += 1
            continue
        i += 1
    return c, hl


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, tj = sys.argv[1], sys.argv[2]
    od, do = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0, 1e9)
    db = hlasitost(src)
    c = json.load(open(tj, encoding="utf-8-sig"))
    ev = [(a, f"▶ ŘEČ {a:.2f}–{e:.2f}") for a, e in behy(db, float(np.percentile(db, 95)) - 25)]
    ev += [(ch["words"][0]["t0"], f"   {n:>3} {ch['words'][0]['t0']:.2f}–{ch['words'][-1]['t1']:.2f} {' '.join(w['w'] for w in ch['words'])}")
           for n, ch in enumerate(c, 1)]
    for t, s in sorted(ev):
        if od <= t <= do:
            print(s)
