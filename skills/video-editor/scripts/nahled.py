"""Mobilní náhled (720×1280, menší soubor ke kontrole a třídění) + kontrola zvuku.

python nahled.py video.mp4 [video.mp4 ...] [--do složka [--jmeno "předpona – "]]
python nahled.py --kontrola video.mp4 [...]     jen kontrola: délka, velikost, kroky zvukových paketů
Vedle videa vznikne <name>_mobil.mp4; s --do se zkopíruje i do cílové složky jako <předpona><name>.mp4.
Zvuk se kopíruje beze změny, takže náhled má stejný zvuk jako ostrá verze.
"""
import argparse, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nastaveni import FFMPEG, FFPROBE


def kontrola_mp4(mp4):
    """(ok, popis): délka, velikost a kroky zvukových paketů. Každý krok musí být 0,0213 s
    (rozbitý loudnorm = šum a ticho na začátku, převod do wav to nepozná)."""
    d = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                       capture_output=True, text=True).stdout.strip()
    out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "a", "-show_entries", "packet=pts_time",
                          "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout.split()
    p = [float(x.strip(",")) for x in out if x.strip(",")]
    spatne = sum(1 for a, b in zip(p, p[1:]) if not 0.020 <= b - a <= 0.0223)
    ok = len(p) >= 10 and not spatne
    return ok, (f"{os.path.basename(mp4)}: {float(d or 0):.2f} s, {os.path.getsize(mp4) / 2**20:.1f} MB, "
                f"pakety zvuku mimo krok {spatne}/{len(p)}{'' if ok else '  ZVUK ŠPATNĚ'}")


def kontrola_zvuku(mp4):
    return kontrola_mp4(mp4)[0]


def nahled(mp4):
    mob = mp4[:-4] + "_mobil.mp4"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", mp4, "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "27", "-c:a", "copy", "-movflags", "+faststart", mob], check=True)
    return mob


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("videa", nargs="+")
    ap.add_argument("--do")
    ap.add_argument("--jmeno", default="")
    ap.add_argument("--kontrola", action="store_true")
    a = ap.parse_args()
    if a.kontrola:
        vysl = [kontrola_mp4(v) for v in a.videa]
        print("\n".join(x for _, x in vysl))
        sys.exit(0 if all(ok for ok, _ in vysl) else 1)
    for v in a.videa:
        if v.endswith("_mobil.mp4"):
            continue  # náhled náhledu ne
        mob = nahled(v)
        if a.do:
            os.makedirs(a.do, exist_ok=True)
            shutil.copy(mob, os.path.join(a.do, a.jmeno + os.path.basename(v)))
        print(kontrola_mp4(v)[1])
