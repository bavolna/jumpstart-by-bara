"""Vypíše slova s časy v zadaných rozsazích: python slova.py words.json 1328-1338 1365-1390"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")

w = json.load(open(sys.argv[1], encoding="utf-8"))
for rng in sys.argv[2:]:
    a, b = map(float, rng.split("-"))
    print(" ".join(f"{x['w']}@{x['s']:.2f}" for x in w if a <= x["s"] <= b))
    print("---")
