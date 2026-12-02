"""Dávka: seznam klipů (přibližné časy + první/poslední slova) -> přepis oken -> hranice -> spec.json.

python davka.py davka.json [--prepsat]
davka.json:
{"src": "video.mp4", "wav": "zvuk 16 kHz mono.wav (z prepis.py)", "work": "vlastní složka na okna",
 "specs": "složka na spec.json", "out_dir": "složka na videa", "prompt": "slova navíc k whisper_prompt ze stylu",
 "clips": [{"name": "01_uvod", "hook": ["řádek 1", "řádek 2"], "prompt": "slova navíc",
            "zvyraznit": ["slovo"], "styl": {...}, "fixes": {...},   # volitelné, přejde do specu
            "pieces": [["00:41:53.6", "00:42:36.0", "první slova", "poslední slova"], ...]}]}
Časy vždy H:MM:SS(.s), stačí přibližně (±3 s), rozhodují slova. Existující spec přeskočí (ruční úpravy hranic zůstanou),
--prepsat vyrobí znovu VŠECHNY (jeden klip = smaž jen jeho spec); už postavený klip pak jako
posun střihu (staré titulky na .stare). Každý wav = vlastní "work" (kolem.py zdroj nerozlišuje).
Okna se přepisují jen s promptem dávky a cachují se podle časů; po změně promptu smaž složku "work". "work" nesdílej se složkou prepis.py (kolem.py by vzal celý přepis místo okna).
Vypíše hranice a varování; buildy pak pouští build_vse.py.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel, snap
from najdi import find, norm
from nastaveni import FFMPEG, JAZYK, WHISPER, WMODEL, prompt_arg, styl


def sec(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def okno(cfg, a, b):
    """Přepis okna [a, b] se slovy (cache podle časů)."""
    zdroj = os.path.splitext(os.path.basename(cfg["wav"]))[0]  # víc dílů ve stejné "work" se nepomíchá
    base = os.path.join(cfg["work"], f"w_{zdroj}_{int(a)}_{int(b)}")
    if not os.path.exists(base + ".words.json"):
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", cfg["wav"], base + ".wav"], check=True)
        prompt = ["--prompt", prompt_arg(cfg["prompt"])] if cfg.get("prompt") else []
        subprocess.run([WHISPER, "-m", WMODEL, "-l", JAZYK, "-fa", "-bs", "1", "-bo", "1", "-np", "-ojf",
                        "-dtw", "large.v3.turbo", *prompt, "-of", base, "-f", base + ".wav"],
                       check=True, capture_output=True)
        segs, off = reel.load_segments(base + ".json", a)
        words = [w for s in segs for w in reel.seg_words(s, off)]
        json.dump(words, open(base + ".words.json", "w", encoding="utf-8"), ensure_ascii=False)
    return json.load(open(base + ".words.json", encoding="utf-8"))


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1], encoding="utf-8-sig"))
    for k in ("src", "wav", "work", "specs", "out_dir"):
        cfg[k] = os.path.abspath(cfg[k])
    vlastni_prompt = cfg.get("prompt", "")  # do specu jen to, co je navíc; whisper_prompt ze stylu přidá reel.py
    cfg["prompt"] = (styl()["whisper_prompt"] + " " + vlastni_prompt).strip()
    os.makedirs(cfg["work"], exist_ok=True)
    os.makedirs(cfg["specs"], exist_ok=True)
    for c in cfg["clips"]:
        spec_path = os.path.join(cfg["specs"], c["name"] + ".spec.json")
        if os.path.exists(spec_path) and "--prepsat" not in sys.argv:
            print(c["name"], "přeskočeno, spec existuje (ruční úpravy zůstávají; --prepsat = vyrobit znovu)")
            continue
        parts, warn = [], []
        for t0, t1, first, last in c["pieces"]:
            a, b = max(0, sec(t0) - 4), sec(t1) + 4
            words = okno(cfg, a, b)
            i, ra = find(words, first, cil_t=sec(t0))
            j, rb = find(words, last, i, cil_t=sec(t1))
            j_last = min(j + len([x for x in last.split() if norm(x)]) - 1, len(words) - 1)
            s = snap.snap_start(cfg["wav"], words[i]["s"])
            e = snap.snap_end(cfg["wav"], words[j_last]["s"])
            if min(ra, rb) < 0.75:
                warn.append(f"slabá shoda {ra:.2f}/{rb:.2f}: '{words[i]['w']}…{words[j_last]['w']}'")
            if e < 0:
                warn.append(f"konec bez pauzy po '{words[j_last]['w']}' @ {-e} (dočasně +0,45 s)")
                e = round(-e + 0.45, 2)
            parts.append([s, e])
        sp = {"src": cfg["src"], "out_dir": cfg["out_dir"], "name": c["name"], "parts": parts,
              "prompt": (vlastni_prompt + " " + c.get("prompt", "")).strip()}
        for k in ("hook", "zvyraznit", "styl", "fixes"):
            if c.get(k):
                sp[k] = c[k]
        json.dump(sp, open(spec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(c["name"], parts, *("POZOR " + w for w in warn))
