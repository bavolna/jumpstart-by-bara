"""Oprava titulků: python oprav.py reel.titulky.json "43=chytím jako" "44=letadlo a" ...

Číslo = pořadí titulku (jak ho vypíše tit.py). Když se změní počet slov, časy se v rámci
titulku rozdělí rovnoměrně podle délky slov. Pak stačí znovu spustit build (titulky se nepřepíšou).
"""
import json, re, sys

sys.stdout.reconfigure(encoding="utf-8")
path = sys.argv[1]
chunks = json.load(open(path, encoding="utf-8-sig"))
args = sys.argv[2:]
if len(args) == 1 and args[0].endswith(".txt"):  # opravy ze souboru (PowerShell rozbíjí „české“ uvozovky)
    args = [l.strip() for l in open(args[0], encoding="utf-8-sig") if re.match(r"\s*\d+\s*=", l)]  # jiné řádky = poznámky
for arg in args:
    num, text = arg.split("=", 1)
    if not num.strip().isdigit() or not 1 <= int(num) <= len(chunks) or not text.split():
        sys.exit(f"Špatný řádek opravy: '{arg}' (číslo 1–{len(chunks)}, text nesmí být prázdný)")
    c = chunks[int(num) - 1]
    old, new = c["words"], text.split()
    old_txt = " ".join(w["w"] for w in old)
    if new == [w["w"] for w in old]:
        continue  # už opraveno (opakovaný build): nechat časy i "z"
    if len(new) == len(old):
        for w, t in zip(old, new):
            w["w"] = t
    else:
        a, b = old[0]["t0"], old[-1]["t1"]
        lens = [len(t) + 1 for t in new]
        tot, acc, ws = sum(lens), 0, []
        for t, l in zip(new, lens):
            t0 = a + (b - a) * acc / tot
            acc += l
            ws.append({"w": t, "t0": round(t0, 3), "t1": round(a + (b - a) * acc / tot, 3)})
        c["words"] = ws
    print(f"{num}: {old_txt}  ->  {text}")
json.dump(chunks, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
