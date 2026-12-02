"""Vypíše úseky, které build ponechá (časy ve zdroji), a hranice částí: python segs.py spec.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel
from nastaveni import styl

sp = json.load(open(sys.argv[1], encoding="utf-8-sig"))
sp["src"] = os.path.abspath(sp["src"])
roz = reel.rozlozeni(sp)
vstupy, segs, casti = reel.plan(sp, styl(sp, roz), roz)
acc = 0.0
print("rozložení:", roz)
for k, s, e, i in segs:
    A = vstupy[k][0]
    print(f"část {i + 1}  zdroj {A + s:8.2f}-{A + e:8.2f}  ({e - s:5.2f} s)  v reelu od {acc:6.2f}")
    acc += e - s
