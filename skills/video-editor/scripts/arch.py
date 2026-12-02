"""Kontaktní arch: snímky videa v zadaných časech s časem v rohu, k prohlížení záběrů bez přehrávání.

python arch.py video.mp4 arch.jpg 1:46-2:12/1 2:20 140.5 [--sloupce 8]
Čas = sekundy nebo m:ss(.s); rozsah od-do/krok. Snímek 135 × 240 (na výšku), 8 sloupců.
Arch si pak prohlédni (Read). Na celé video stačí krok 4 s, na hledání momentů 1 s, na hranici 0,25–0,5 s.
"""
import argparse, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nastaveni import FFMPEG

W, H = 135, 240


def sek(t):
    p = t.split(":")
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(p)))


def casy(argy):
    for a in argy:
        if "-" in a:
            rozsah, _, krok = a.partition("/")
            od, do = (sek(x) for x in rozsah.split("-"))
            k = float(krok or 1)
            n = int((do - od) / k + 1e-9)
            yield from (od + i * k for i in range(n + 1))
        else:
            yield sek(a)


ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("arch")
ap.add_argument("casy", nargs="+")
ap.add_argument("--sloupce", type=int, default=8)
a = ap.parse_args()

tiles = []
for t in casy(a.casy):
    p = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{t:.2f}", "-i", a.video, "-frames:v", "1",
                        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    if p.returncode:   # chybějící nebo rozbité video; čas za koncem videa projde a dá černé políčko
        sys.exit(f"ffmpeg selhal v čase {t:.2f}: {p.stderr.decode('utf-8', 'replace').strip()[-300:]}")
    im = (np.frombuffer(p.stdout, np.uint8)[:W * H * 3].reshape(H, W, 3).copy()
          if len(p.stdout) >= W * H * 3 else np.zeros((H, W, 3), np.uint8))
    cv2.rectangle(im, (0, 0), (78, 16), (0, 0, 0), -1)
    cv2.putText(im, f"{int(t // 60)}:{t % 60:04.1f}", (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
    tiles.append(im)
while len(tiles) % a.sloupce:
    tiles.append(np.zeros((H, W, 3), np.uint8))
radky = [cv2.hconcat(tiles[i:i + a.sloupce]) for i in range(0, len(tiles), a.sloupce)]
ok, buf = cv2.imencode(".jpg", cv2.vconcat(radky))
os.makedirs(os.path.dirname(os.path.abspath(a.arch)), exist_ok=True)
buf.tofile(a.arch)   # tofile kvůli diakritice v cestě (cv2.imwrite ji na Windows neumí)
print(f"{len(radky) * a.sloupce} políček -> {a.arch}")
