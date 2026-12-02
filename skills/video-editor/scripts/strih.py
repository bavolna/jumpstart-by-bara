"""Sestřih ze záběrů bez mluvení: úseky různou rychlostí, fotky s přiblížením, přechody, hudba pod celým videem.

python strih.py strih.json [--jen N,M]
strih.json (cesty absolutní nebo relativní ke strih.json):
{
  "vystup": "vystup/reel.mp4",
  "zdroje": {
    "M": {"src": "zdroj/IMG_6638.MOV"},
    "F": {"src": "zdroj/plan.jpg", "vyrez": "1012:1800:236:0", "zoom": 0.07},
    "P": {"src": "prace/predel.png", "zoom": 0.04}
  },
  "segmenty": [["M", 0.0, 7.5, 3, "krabice"], ["F", 0, 3.0, 1, "fotka plánu", {"prechod": "prolnuti"}], ...],
  "stmivani": {"zacatek": 0.5, "konec": 1.0},
  "puvodni_zvuk": false,
  "hudba": {"src": "hudba/skladba.ogg", "konec": 128.7, "zacatek": 0, "hlasitost": 0.8}
}
Segment = [zdroj, od, do, zrychlení, popis], volitelně se slovníkem úprav. U fotky je od/do jen délka v záběru (zrychlení 1).
Video i fotka se ořežou na střed do 9:16 (1080 × 1920); jiný výřez = "vyrez" w:h:x:y v px zdroje
(po otočení podle metadat telefonu, jak ho ukáže arch; "otoceni" až po výřezu, u 90° je tedy výřez ještě neotočený). Fotka se plynule přibližuje o "zoom" (výchozí 0.06).
"otoceni" = stupně po směru hodinových ručiček: 90, 180, 270 beze ztráty, jiný úhel (záběr nakřivo, např. -3)
obraz přiblíží, aby v rozích nebyla černá. "zrcadlo": true = převrátit vodorovně.
Úpravy úseku: "vyrez", "zoom", "otoceni", "zrcadlo" platí místo zdroje jen pro ten úsek. "prechod" = přechod
z předchozího úseku: "prolnuti" (xfade fade), "stmivani" (přes černou), "zesvetleni" (přes bílou) nebo jiný přechod
ffmpeg xfade (wipeleft, slideup, circleopen…); "delka" v s (výchozí 0.5, u stmívání 1.0). Úseky se v přechodu
překrývají: reel je o délku přechodu kratší, čas ve výpisu je začátek přechodu.
"stmivani" ve strih.json = začátek z černé a konec do černé (s), ztlumí i původní zvuk.
Délky úseků, přechodů i stmívání se zaokrouhlí na desetiny s.
HDR video (HLG, PQ) se převede na SDR. Původní zvuk zůstane jen u úseků do 2× (atempo drží
výšku), rychlejší úseky a fotky jsou tiché. Hudba: "konec" a dorovnání na délku viz
reference/hudba.md; "hlasitost" = hudba pod původním zvukem (jen s "puvodni_zvuk": true).
Úseky se staví do prace/<jméno výstupu>_useky/ (vedle strih.json) a znovu se nestaví, dokud se
nezmění úsek, soubor zdroje ani skript; vložený nebo smazaný úsek přestaví i všechny za ním.
Přechod (NNN_prechod.mkv) a úsek oříznutý o přechody a stmívání (NNN_telo.mkv) se stříhají z hotových úseků.
Cache se řídí jménem výstupu: mezi verzemi ho neměň, starší verzi si zkopíruj.
--jen 3,7 = navíc vynuť přestavění úseků 3 a 7 (čísla z výpisu, od 0).
"puvodni_zvuk": true potřebuje u všech videí zvukovou stopu.
"""
import argparse, hashlib, json, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nastaveni import FFMPEG, FFPROBE
from nahled import kontrola_zvuku

W, H, FPS = 1080, 1920, 30
BT709 = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,"   # štítky i z HDR zdroje; concat je bere z 1. úseku
TONEMAP = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"
FADE = 0.05
PRECHODY = {"prolnuti": "fade", "stmivani": "fadeblack", "zesvetleni": "fadewhite"}
UPRAVY = ("vyrez", "zoom", "otoceni", "zrcadlo")   # klíče zdroje, které jde přepsat u úseku
ENC = ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-r", f"{FPS}", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]


def run(args):
    r = subprocess.run([FFMPEG, "-v", "error", "-y", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg selhal:\n" + r.stderr[-3000:])


def delka(f):
    return float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout.strip())


def je_fotka(p):
    return os.path.splitext(p)[1].lower() in (".jpg", ".jpeg", ".jfif", ".png", ".webp", ".heic", ".heif", ".avif", ".bmp", ".tif", ".tiff")


def je_hdr(p):
    t = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                        "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    return t in ("arib-std-b67", "smpte2084")


def desetiny(t):
    return round(float(t) * 10) / 10


def otoc(z):
    """Filtry pro "otoceni" a "zrcadlo", za výřezem. Na 9:16 se obraz škáluje až po nich."""
    a = float(z.get("otoceni", 0))
    q = round(a / 90)
    r = a - 90 * q                                            # zbytek po násobcích 90°, -45..45
    f = ["", "transpose=clock,", "hflip,vflip,", "transpose=cclock,"][q % 4]
    if abs(r) >= 0.05:
        c, s = math.cos(math.radians(r)), abs(math.sin(math.radians(r)))
        k = f"(0.995*min(iw/(iw*{c:.5f}+ih*{s:.5f}),ih/(iw*{s:.5f}+ih*{c:.5f})))"   # největší výřez bez černých rohů
        f += (f"scale=w='trunc(iw/{k}/2)*2':h='trunc(ih/{k}/2)*2':flags=lanczos,"
              f"rotate={math.radians(r):.5f}:ow='trunc(iw*{k}/2)*2':oh='trunc(ih*{k}/2)*2',")
    return f + ("hflip," if z.get("zrcadlo") else "")


def postav(f, podpis, vynutit, args):
    """Postaví f příkazem args(), jen když se změnil podpis nebo je vynucené. Vrátí True, když stavěl."""
    pf = f + ".json"
    if not vynutit and os.path.isfile(f) and os.path.isfile(pf) and open(pf, encoding="utf-8").read() == podpis:
        return False
    if os.path.isfile(pf):
        os.remove(pf)                                        # přerušený build nesmí nechat platný podpis
    run([*args(), f])
    open(pf, "w", encoding="utf-8").write(podpis)
    return True


ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--jen", default="", help="čísla úseků k přestavění, např. 3,7")
a = ap.parse_args()
base = os.path.dirname(os.path.abspath(a.spec))
absp = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
spec = json.load(open(a.spec, encoding="utf-8-sig"))
out = absp(spec["vystup"])
useky = os.path.join(base, "prace", os.path.splitext(os.path.basename(out))[0] + "_useky")   # ne do vystup\
os.makedirs(useky, exist_ok=True)
os.makedirs(os.path.dirname(out), exist_ok=True)
VERZE = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:8]   # úprava skriptu = přestavět úseky
zdroje = {k: dict(v, src=absp(v["src"])) for k, v in spec["zdroje"].items()}
for k, z in zdroje.items():
    if not os.path.isfile(z["src"]):
        sys.exit(f"zdroj {k} neexistuje: {z['src']}")
puvodni = spec.get("puvodni_zvuk", False)
jen = {int(x) for x in a.jen.split(",") if x.strip()}
ticho = lambda D: ["-f", "lavfi", "-t", f"{D}", "-i", "anullsrc=r=48000:cl=stereo"]
stm = spec.get("stmivani", {})
s_zac, s_kon = desetiny(stm.get("zacatek", 0)), desetiny(stm.get("konec", 0))

U, delky = [], {}
for i, (k, od, do, x, popis, *volby) in enumerate(spec["segmenty"]):
    if isinstance(popis, dict):                             # úpravy bez popisu
        popis, volby = "", [popis]
    u = volby[0] if volby else {}
    navic = set(u) - {"prechod", "delka", *UPRAVY}
    if navic or ("delka" in u and "prechod" not in u) or ("prechod" in u and i == 0):
        sys.exit(f"úsek {i} ({popis}): úpravy {u} – povolené {['prechod', 'delka', *UPRAVY]}, "
                 "delka jen s prechod, první úsek bez přechodu (začátek z černé = \"stmivani\")")
    z = dict(zdroje[k], **{kk: u[kk] for kk in UPRAVY if kk in u})
    if not je_fotka(z["src"]):
        if k not in delky:
            delky[k] = delka(z["src"])
        if do > delky[k] + 0.05:   # jinak zamrzlý obraz a ticho až do délky úseku
            sys.exit(f"úsek {i} ({popis}): konec {do} s je za koncem zdroje {k} ({delky[k]:.2f} s)")
    st = os.stat(z["src"])
    p = u.get("prechod")
    U.append({"k": k, "od": od, "do": do, "x": x, "popis": popis, "z": z, "nazev": p,
              "D": max(0.1, round((do - od) / x * 10) / 10),       # celé desetiny = 3 snímky, jinak MKV zaokrouhlí čas a na spojích ujede zvuk
              "typ": PRECHODY.get(p, p), "d": max(0.1, desetiny(u.get("delka", 1.0 if p == "stmivani" else 0.5))) if p else 0,
              "podpis": json.dumps([VERZE, z, st.st_mtime, st.st_size, od, do, x, puvodni])})   # změna úseku nebo souboru = přestavět
for i, u in enumerate(U):
    u["ven"] = U[i + 1]["d"] if i + 1 < len(U) else 0                  # přechod do dalšího úseku
    u["fi"], u["fo"] = (s_zac if i == 0 else 0), (s_kon if i == len(U) - 1 else 0)
    u["T"] = round(u["D"] - u["d"] - u["ven"], 3)                       # délka bez překryvů s přechody
    if u["T"] < u["fi"] + u["fo"] - 1e-6:
        sys.exit(f"úsek {i} ({u['popis']}): {u['D']} s je málo na přechody a stmívání kolem něj "
                 f"({u['d']} + {u['ven']} + {u['fi'] + u['fo']} s)")

lst, total, hdr_zdroje, nove = [], 0.0, {}, set()
for i, u in enumerate(U):
    k, od, do, x, z, D = u["k"], u["od"], u["do"], u["x"], u["z"], u["D"]
    f = os.path.join(useky, f"{i:03d}.mkv")
    vyrez = (f"crop={z['vyrez']}," if z.get("vyrez") else "") + otoc(z)
    if je_fotka(z["src"]):
        n = max(1, int(round(D * FPS)))
        vf = (f"[0:v]{vyrez}scale={2*W}:{2*H}:force_original_aspect_ratio=increase:flags=lanczos,crop={2*W}:{2*H},"
              f"zoompan=z='1+{z.get('zoom', 0.06)}*on/{n}':d={n}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS},"
              f"setsar=1,format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{BT709}"   # JPEG je full range, BT.601
              f"trim=duration={D}[v]")
        args = lambda: ["-i", z["src"], *ticho(D), "-filter_complex", vf, "-map", "[v]", "-map", "1:a",
                        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "pcm_s16le", "-t", f"{D}"]
    else:
        if k not in hdr_zdroje:
            hdr_zdroje[k] = je_hdr(z["src"])
        hdr = TONEMAP if hdr_zdroje[k] else ""
        vf = (f"[0:v]setpts=(PTS-STARTPTS)/{x},fps={FPS},{vyrez}{hdr}"
              f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709:out_range=tv,"
              f"crop={W}:{H},setsar=1,format=yuv420p,{BT709}"
              f"tpad=stop_mode=clone:stop_duration=0.2,trim=duration={D}[v]")
        if puvodni and x <= 2:
            tempo = f"atempo={x}," if x != 1 else ""
            fc = (vf + f";[0:a]aresample=48000,{tempo}asetpts=N/SR/TB,apad,atrim=duration={D},"
                  f"afade=t=in:d={FADE},afade=t=out:st={max(D - FADE, 0)}:d={FADE}[a]")
            extra, amap = [], "[a]"
        else:
            fc, extra, amap = vf, ticho(D), "1:a"
        args = lambda: ["-ss", f"{od:.3f}", "-t", f"{do - od:.3f}", "-i", z["src"], *extra, "-filter_complex", fc,
                        "-map", "[v]", "-map", amap, *ENC]
    if postav(f, u["podpis"], i in jen, args):
        nove.add(i)
    zac = total - u["d"]
    print(f"{i:03d} {zac:7.2f}s +{D:5.2f}s  {k} {od:7.1f}-{do:7.1f} ×{x:<4} {u['popis']}"
          + (f"  ({u['nazev']} {u['d']} s)" if u["d"] else ""), flush=True)
    total = zac + D

    if u["d"]:   # přechod z konce předchozího úseku do začátku tohohle
        p, d = U[i - 1], u["d"]
        A = round(p["D"] - d, 3)
        fp = os.path.join(useky, f"{i:03d}_prechod.mkv")
        fc = (f"[0:v]fps={FPS},trim=start={A}:end={p['D']},setpts=PTS-STARTPTS[x];"
              f"[1:v]fps={FPS},trim=end={d},setpts=PTS-STARTPTS[y];"   # xfade dává 4:4:4, concat potřebuje 4:2:0 jako ostatní kousky
              f"[x][y]xfade=transition={u['typ']}:duration={d}:offset=0,format=yuv420p,{BT709}trim=duration={d}[v];"
              f"[0:a]atrim=start={A},asetpts=N/SR/TB[p];[1:a]atrim=end={d},asetpts=N/SR/TB[q];"
              f"[p][q]acrossfade=d={d},apad,atrim=duration={d}[a]")
        postav(fp, json.dumps([VERZE, p["podpis"], u["podpis"], u["typ"], d]), bool({i - 1, i} & nove),
               lambda: ["-i", os.path.join(useky, f"{i - 1:03d}.mkv"), "-i", f, "-filter_complex", fc,
                        "-map", "[v]", "-map", "[a]", *ENC])
        lst.append(fp)
    if not (u["d"] or u["ven"] or u["fi"] or u["fo"]):
        lst.append(f)
    elif u["T"] > 0:   # úsek bez částí, které jsou v přechodech, se stmíváním na začátku a konci reelu
        T, b = u["T"], round(D - u["ven"], 3)
        vf = f"[0:v]fps={FPS},trim=start={u['d']}:end={b},setpts=PTS-STARTPTS"
        af = f"[0:a]atrim=start={u['d']}:end={b},asetpts=N/SR/TB"
        if u["fi"]:
            vf += f",fade=t=in:d={u['fi']}"
            af += f",afade=t=in:d={u['fi']}"
        if u["fo"]:
            vf += f",fade=t=out:st={T - u['fo']:.3f}:d={u['fo']}"
            af += f",afade=t=out:st={T - u['fo']:.3f}:d={u['fo']}"
        ft = os.path.join(useky, f"{i:03d}_telo.mkv")
        postav(ft, json.dumps([VERZE, u["podpis"], u["d"], u["ven"], u["fi"], u["fo"]]), i in nove,
               lambda: ["-i", f, "-filter_complex", f"{vf},{BT709}null[v];{af},apad,atrim=duration={T}[a]",
                        "-map", "[v]", "-map", "[a]", *ENC])
        lst.append(ft)

seznam = os.path.join(useky, "seznam.txt")
open(seznam, "w", encoding="utf-8").write("".join("file '" + f.replace("\\", "/").replace("'", "'\\''") + "'\n" for f in lst))
hudba = spec.get("hudba")
spojene = out if not hudba else os.path.join(useky, "bez_hudby.mkv")
run(["-f", "concat", "-safe", "0", "-i", seznam, "-c:v", "copy",
     *(["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"] if not hudba else ["-c:a", "copy"]), spojene])
L = delka(spojene)
if abs(L - total) > 0.1:
    print(f"POZOR délka {L:.2f} s, podle úseků a přechodů má být {total:.2f} s")

if hudba:
    src = absp(hudba["src"])
    zac = float(hudba.get("zacatek", 0))
    konec = float(hudba.get("konec") or delka(src))
    cil = L - 0.4
    tempo = (konec - zac) / cil
    if 0.94 <= tempo <= 1.06:
        af = f"atrim=start={zac}:end={konec},asetpts=N/SR/TB,atempo={tempo:.4f},"
        dozneni = 0.5
        print(f"hudba: tempo ×{tempo:.3f}, dozní v {cil:.1f} s")
    elif konec - zac >= L:
        af = f"atrim=start={zac}:end={konec},asetpts=N/SR/TB,"
        dozneni = 2.0
        print(f"hudba: delší o {konec - zac - L:.1f} s, ořez s dozněním 2 s")
    else:
        sys.exit(f"hudba je o {L - (konec - zac):.1f} s kratší než video ({L:.1f} s) – vyber delší skladbu nebo zkrať střih")
    af += (f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,asetpts=N/SR/TB,afade=t=in:d=0.08,"
           f"apad,atrim=0:{L:.3f},afade=t=out:st={L - dozneni:.3f}:d={dozneni}")
    if puvodni:
        fc = f"[1:a]{af},volume={hudba.get('hlasitost', 0.8)}[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]"
    else:
        fc = f"[1:a]{af}[a]"
    run(["-i", spojene, "-i", src, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])

print(f"celkem {L:.1f} s -> {out}")
print("zvuk OK" if kontrola_zvuku(out) else "POZOR zvuk: nerovnoměrné pakety (reference/pasti.md, Zvuk)")
