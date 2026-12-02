"""Titulky reelu s časy a čísly řádků (pro oprav.py): python tit.py reel.titulky.json
Přepis reelu do souboru (UTF-8): python tit.py reel.titulky.json --text prepis.txt
(PowerShell 5.1 by přesměrováním > zapsal UTF-16, proto výstup do souboru zapisuje skript sám.)"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
c = json.load(open(sys.argv[1], encoding="utf-8-sig"))
if "--text" in sys.argv:
    if sys.argv.index("--text") + 1 >= len(sys.argv):
        sys.exit("--text chce cestu k výstupnímu souboru")
    out = os.path.abspath(sys.argv[sys.argv.index("--text") + 1])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(" ".join(w["w"] for x in c for w in x["words"]) + "\n")
else:
    for i, x in enumerate(c, 1):
        print(f"{i:>3} {x['words'][0]['t0']:6.2f}  {' '.join(w['w'] for w in x['words'])}")
