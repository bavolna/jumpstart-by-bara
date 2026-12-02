"""Najde časy části podle úvodních a závěrečných slov a dorovná je do pauz (snap.py).

python najdi.py zvuk.wav plan.json
plan.json: {"klip": [["words.json", "první slova věty", "poslední slova věty"], ...], ...}
Vypíše {"klip": [[start, end], ...]}; záporný konec = řečník navazuje bez pauzy, zkontrolovat ručně.
Text přepisu se od whisperu liší, proto se hledá podobnost (difflib), ne přesná shoda.
"""
import difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snap
sys.stdout.reconfigure(encoding="utf-8")


def norm(w):
    return re.sub(r"[^\w%]", "", w.lower())


def find(words, phrase, from_i=0, cil_t=None):
    """Nejlepší shoda fráze; při stejně dobré shodě (krátké „a to je") ta nejblíž času cil_t."""
    p = [norm(x) for x in phrase.split() if norm(x)]
    ws = [norm(w["w"]) for w in words]
    best, bi = 0, None
    for i in range(from_i, len(ws) - len(p) + 1):
        r = difflib.SequenceMatcher(None, " ".join(ws[i:i + len(p)]), " ".join(p)).ratio()
        if r > best + 1e-9 or (cil_t is not None and bi is not None and abs(r - best) <= 1e-9
                               and abs(words[i]["s"] - cil_t) < abs(words[bi]["s"] - cil_t)):
            best, bi = r, i
    if bi is None:
        sys.exit(f"Fráze '{phrase}' se v okně nenašla (prázdné okno, nebo je za ní málo slov; zkontroluj časy a slova)")
    return bi, best


if __name__ == "__main__":
    wav, plan = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8-sig"))
    out, warn = {}, []
    for clip, parts in plan.items():
        res = []
        for wf, a, b in parts:
            words = json.load(open(wf, encoding="utf-8"))
            i, ra = find(words, a)
            j, rb = find(words, b, i)
            j_last = min(j + len([x for x in b.split() if norm(x)]) - 1, len(words) - 1)
            s, e = snap.snap_start(wav, words[i]["s"]), snap.snap_end(wav, words[j_last]["s"])
            res.append([s, e])
            if min(ra, rb) < 0.75:
                warn.append(f"{clip}: slabá shoda ({ra:.2f}/{rb:.2f}) '{a}' / '{b}'")
            if e < 0:
                warn.append(f"{clip}: konec bez pauzy po '{words[j_last]['w']}' @ {-e}")
        out[clip] = res
    print(json.dumps(out))
    for w in warn:
        print("POZOR", w)
