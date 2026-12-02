"""Postaví víc reelů najednou: python build_vse.py spec.json [spec.json ...] | složka_se_specy [--jen-titulky]

--jen-titulky: jen přepis do <name>.titulky.json, bez videa (korektura textu patří před render).
Před buildem použije opravy titulků ze souboru <name>_opravy.txt vedle specu (řádky "N=text", oprav.py),
pokud titulky.json už existuje. Verze <name>_bez_hooku bere opravy hlavního reelu, nemá-li vlastní.
Opravy jdou podle čísel řádků: kdo titulky.json smaže nebo nechá vyrobit znovu, dá i _opravy.txt na .stare.
Složku pouštěj jen se specy, které se mají opravdu přestavět (hotové reely by se změnily člověku pod rukama).
Build sám přečasuje titulky podle zvuku a ověří hranice částí; jeho POZOR vypíše pod reel.
Pak zkontroluje zvuk (kontrola_mp4 v nahled.py). Jeden reel ≈ 1–4 min (přesné časy = whisper po oknech); pouštěj na pozadí.
"""
import glob, json, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from nahled import kontrola_mp4

jen_titulky = "--jen-titulky" in sys.argv
specs = []
for x in sys.argv[1:]:
    if x == "--jen-titulky":
        continue
    specs += sorted(glob.glob(os.path.join(x, "*.spec.json"))) if os.path.isdir(x) else [x]
spatne, pozor = [], 0
for f in specs:
    sp = json.load(open(f, encoding="utf-8-sig"))
    n, od = sp["name"], sp["out_dir"]
    op = os.path.join(os.path.dirname(f), n + "_opravy.txt")
    if not os.path.exists(op) and n.endswith("_bez_hooku"):
        op = os.path.join(os.path.dirname(f), n[:-len("_bez_hooku")] + "_opravy.txt")
    tj = os.path.join(od, n + ".titulky.json")
    if os.path.exists(op) and os.path.exists(tj):
        r = subprocess.run([sys.executable, os.path.join(D, "oprav.py"), tj, op], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.returncode != 0:
            spatne.append(n)
            print(n, "CHYBA OPRAV", (r.stderr or r.stdout)[-800:], flush=True)
            continue
    r = subprocess.run([sys.executable, os.path.join(D, "reel.py"), "build", f] + (["--jen-titulky"] if jen_titulky else []),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    radky = []
    if r.returncode != 0:
        stav = "CHYBA " + (r.stderr or r.stdout)[-800:]
    elif jen_titulky:
        stav = "OK (jen titulky)"
    else:
        ok, popis = kontrola_mp4(os.path.join(od, n + ".mp4"))
        stav = "OK" if ok else "ZVUK ŠPATNĚ"
        vysl = json.loads(r.stdout.strip().splitlines()[-1])
        radky = vysl.get("pozor", []) + [popis]
        if "max_skok_oci_mezi_castmi" in vysl:
            radky.append(f"skok očí na spojích částí nejvýš {vysl['max_skok_oci_mezi_castmi']} px (spoje.json)")
        pozor += sum(1 for x in radky if x.startswith("POZOR"))
    if not stav.startswith("OK"):
        spatne.append(n)
    print(n, stav, *("\n    " + x for x in radky), flush=True)
print("hotovo; chyby:", spatne or "žádné", "| POZOR:", pozor or "žádné")
