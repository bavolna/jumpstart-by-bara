"""Slova s časy kolem zadaného místa z cache oken (davka.py): python kolem.py slozka_oken od-do [od-do ...]"""
import glob, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")

d = sys.argv[1]
wins = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(d, "*.words.json"))]
for rng in sys.argv[2:]:
    a, b = map(float, rng.split("-"))
    hit = [w for w in wins if w and w[0]["s"] <= a + 2 and w[-1]["s"] >= b - 2]
    print(f"-- {rng}")
    print(" ".join(f"{x['w']}@{x['s']:.2f}" for x in (hit[0] if hit else []) if a <= x["s"] <= b) or "nenalezeno")
