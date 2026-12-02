"""Podrobná minutáž celého videa: zvuk 16 kHz mono + přepis whisperem s časy.

python prepis.py video.mp4 pracovni_slozka [--prompt "jména, odborná slova navíc"]
Vyrobí v pracovní složce:
  <jméno>.wav          zvuk pro snap.py, energie.py a davka.py
  <jméno>.json         výstup whisperu (časy tokenů)
  <jméno>.minutaz.txt  řádky "[0:41:53.6] text" k výběru momentů
  <jméno>.words.json   slova s časy (slova.py)
S grafickou kartou NVIDIA trvá hodina záznamu zhruba 20–25 min, na procesoru násobně déle. Už hotové kroky přeskočí.
"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel
from nastaveni import FFMPEG, JAZYK, WHISPER, WMODEL, prompt_arg, styl

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("slozka")
ap.add_argument("--prompt", default="", help="slova navíc k whisper_prompt ze stylu")
ap.add_argument("--jen-zvuk", action="store_true", help="jen wav (minutáž už je, např. VTT s časy)")
a = ap.parse_args()

os.makedirs(a.slozka, exist_ok=True)
base = os.path.join(a.slozka, os.path.splitext(os.path.basename(a.video))[0])
if not os.path.exists(base + ".wav"):
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000", base + ".wav"], check=True)
if a.jen_zvuk:
    sys.exit(print("zvuk:", base + ".wav"))
if not os.path.exists(base + ".json"):
    prompt = ["--prompt", prompt_arg((styl()["whisper_prompt"] + " " + a.prompt).strip())]
    subprocess.run([WHISPER, "-m", WMODEL, "-l", JAZYK, "-fa", "-bs", "1", "-bo", "1", "-np", "-ojf",
                    "-dtw", "large.v3.turbo", *prompt, "-of", base, "-f", base + ".wav"], check=True)
segs, _ = reel.load_segments(base + ".json", 0)
with open(base + ".minutaz.txt", "w", encoding="utf-8") as f:
    for s in segs:
        f.write(f"[{reel.fmt(s['offsets']['from'] / 1000)}] {s['text'].strip()}\n")
reel.cmd_words(base + ".json", 0, base + ".words.json")
print("minutáž:", base + ".minutaz.txt")
