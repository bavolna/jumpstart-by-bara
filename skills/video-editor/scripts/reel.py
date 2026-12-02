"""Střih reelu z dlouhého videa: střih bez pauz -> 9:16 -> titulky slovo po slově přesně do řeči -> render.

Použití:
  python reel.py text  <whisper.json> <offset_s>                 vypíše přepis s časy
  python reel.py words <whisper.json> <offset_s> <out.json>      uloží slova s časy
  python reel.py build <spec.json> [--jen-titulky]               postaví reel; --jen-titulky = jen přepis do titulky.json

spec.json:
  {"src": "...mp4", "out_dir": "...", "name": "reel1",
   "parts": [[1322.4, 1371.0], ...],          # části ve zdroji (s), lepí se v tomhle pořadí
   "hook": ["myšlenka", "pointa"],             # černý pruh nahoře; vynechat = verze bez háčku
   "prompt": "slova pro whisper",              # navíc k whisper_prompt ze stylu (jména, odborná slova)
   "zvyraznit": ["manipulace"],                # slova trvale jinou barvou (viz config/styl.json)
   "styl": {"titulky": {"velikost": 80}},      # přepis výchozího stylu jen pro tenhle reel
   "konec_s": 0.8,                             # kolik nechat za posledním slovem (výchozí strih.konec_s ve stylu)
   "rozlozeni": "ctverec",                     # vyska / ctverec; vynechat = ctverec u záznamu na šířku pod 1080p
   "zarovnat_x": false,                        # ctverec: nedorovnávat oči na spojích částí (výchozí dorovná)
   "fixes": {"špatně": "dobře"}}              # jen při prvním přepisu; mění každé slovo, které řetězec obsahuje
Titulky se při prvním buildu uloží do <out_dir>/<name>.titulky.json; když soubor existuje, použije se
(ruční opravy přes oprav.py tak zůstanou). Slovo s "z": true v titulky.json se zvýrazní taky.
Každý build pak: časy slov podle zvuku reelu (casy.py, hlášení <name>.casy.txt, zapíše do titulky.json),
řádky kratší než 0,35 s sloučí jen v zobrazení, hranice částí ověří zvukem (hranice.py, <name>.hranice.txt),
spoje zapíše do <name>.spoje.json. Poslední řádek výstupu = JSON se seznamem "pozor".
"""
import json, os, re, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nastaveni import FFMPEG, JAZYK, WHISPER, WMODEL, YUNET, ass_barva, prompt_arg, styl as nacti_styl
import casy, hranice


def load_segments(path, offset):
    with open(path, encoding="utf-8", errors="replace") as f:
        j = json.load(f)
    return j["transcription"], float(offset)


def fmt(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:04.1f}"


def cmd_text(path, offset):
    segs, off = load_segments(path, offset)
    for s in segs:
        print(f"[{fmt(off + s['offsets']['from'] / 1000)}] {s['text'].strip()}")


def seg_words(seg, off):
    """Slova segmentu s časy. Text ze segmentu (správné UTF-8), časy z tokenů (DTW, jinak offsety).
    S -fa whisper DTW vypne (t_dtw = -1), takže reálně jedou offsety; prahy snap.py jsou laděné na ně."""
    text_words = seg["text"].split()
    toks = [t for t in seg.get("tokens", []) if not t["text"].startswith("[_")]
    groups = []
    for t in toks:
        tt = t["text"]
        start = (t["t_dtw"] / 100.0) if t.get("t_dtw", -1) and t.get("t_dtw", -1) > 0 else t["offsets"]["from"] / 1000
        end = t["offsets"]["to"] / 1000
        if tt.startswith(" ") or not groups:
            groups.append([start, end])
        else:
            groups[-1][1] = end
    s0, s1 = seg["offsets"]["from"] / 1000, seg["offsets"]["to"] / 1000
    if len(groups) != len(text_words):
        # nesedí počet: rozdělit čas segmentu podle délky slov
        lens = np.array([len(w) + 1 for w in text_words], float)
        edges = s0 + (s1 - s0) * np.concatenate([[0], np.cumsum(lens) / lens.sum()])
        groups = [[edges[i], edges[i + 1]] for i in range(len(text_words))]
    out = []
    for i, w in enumerate(text_words):
        a, b = groups[i]
        if i + 1 < len(groups):
            b = min(max(b, a + 0.08), groups[i + 1][0] + 0.25)
        out.append({"w": w, "s": round(off + a, 3), "e": round(off + max(b, a + 0.08), 3)})
    return out


def cmd_words(path, offset, out):
    segs, off = load_segments(path, offset)
    words = [w for s in segs for w in seg_words(s, off)]
    with open(out, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=0)
    print(f"{len(words)} slov -> {out}")


def run(args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode != 0:
        sys.exit(f"Chyba: {' '.join(args[:3])}...\n{r.stderr[-2000:]}")
    return r


def detect_silences(src, a, b, st):
    r = subprocess.run([FFMPEG, "-hide_banner", "-ss", str(a), "-to", str(b), "-i", src, "-vn",
                        "-af", f"silencedetect=noise={st['ticho_db']}dB:d={st['ticho_min_s']}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    sil, s0 = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", line)
        if m:
            s0 = float(m.group(1))
        m = re.search(r"silence_end: (-?[\d.]+)", line)
        if m and s0 is not None:
            sil.append((s0, float(m.group(1))))
            s0 = None
    return sil  # časy relativně k a


def keep_segments(ps, pe, silences, keep_s, tail=0.28):
    """Úseky k ponechání v části [ps, pe]: pauzy uvnitř zkrátit, okraje dorovnat na ticho."""
    pad = keep_s / 2
    for s, e in silences:
        if s - 0.3 <= ps <= e:          # začátek v tichu nebo těsně před ním -> začít až po tichu
            ps = max(ps, e - pad)
        if s <= pe <= e + 0.3:          # konec v tichu -> nechat doznít poslední slovo
            pe = min(pe, s + tail)
    keep, cur = [], ps
    for s, e in silences:
        if e <= ps or s >= pe or e >= pe or e - s <= keep_s:
            continue
        keep.append((cur, s + pad))
        cur = e - pad
    keep.append((cur, pe))
    return [(round(a, 3), round(b, 3)) for a, b in keep if b - a > 0.12]


def rozlozeni(sp):
    """vyska = výřez 9:16 podle obličeje; ctverec = záznam na šířku pod 1080p (výřez na výšku by byl 2,7× zvětšený)."""
    r = sp.get("rozlozeni")
    if r:
        if r not in ("vyska", "ctverec"):
            sys.exit(f"Neznámé rozlozeni '{r}' (vyska / ctverec)")
        return r
    import cv2
    cap = cv2.VideoCapture(sp["src"])
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    if not H:
        sys.exit(f"Zdroj nejde otevřít: {sp['src']}")
    return "ctverec" if W > H and H < 1000 else "vyska"


def plan(sp, st, roz):
    """Vstupy ffmpegu [(A, B)] ve zdroji, ponechané úseky [(vstup, s, e, část)] s časy relativně k A svého vstupu
    a skutečné hranice částí ve zdroji [(začátek, konec)] po dorovnání do ticha."""
    parts = sp.get("parts") or [[sp["start"], sp["end"]]]
    keep_s = st["strih"]["ticho_ponechat_s"]
    konec = sp.get("konec_s", st["strih"]["konec_s"])
    if roz == "ctverec":  # každá část vlastní vstup: nedekóduje se záznam mezi částmi
        vstupy = [(max(0.0, p0 - 1.0), p1 + 1.0) for p0, p1 in parts]
    else:
        vstupy = [(max(0.0, min(p[0] for p in parts) - 1.0), max(p[1] for p in parts) + 1.0)]
    ticha = [detect_silences(sp["src"], A, B, st["strih"]) for A, B in vstupy]
    segs, casti = [], []
    for i, (p0, p1) in enumerate(parts):
        k = i if roz == "ctverec" else 0
        A = vstupy[k][0]
        moje = keep_segments(p0 - A, p1 - A, ticha[k], keep_s, konec if i == len(parts) - 1 else 0.28)
        if not moje:
            sys.exit(f"Z části {i + 1} ({p0}–{p1}) nic nezbylo, zkontroluj parts ve specu")
        segs += [(k, s, e, i) for s, e in moje]
        casti.append((round(A + moje[0][0], 3), round(A + moje[-1][1], 3)))
    return vstupy, segs, casti


def face_x(src, a, segs):
    import cv2
    cap = cv2.VideoCapture(src)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    det = cv2.FaceDetectorYN.create(YUNET, "", (W // 2, H // 2), 0.7)
    xs_all = []
    for s, e in segs:
        xs = []
        for t in np.linspace(s, e, num=max(2, min(6, int((e - s) / 0.7) + 1))):
            cap.set(cv2.CAP_PROP_POS_MSEC, (a + t) * 1000)
            ok, fr = cap.read()
            if not ok:
                continue
            _, faces = det.detect(cv2.resize(fr, (W // 2, H // 2)))
            if faces is not None and len(faces):
                f = max(faces, key=lambda f: f[2] * f[3])
                xs.append((f[0] + f[2] / 2) * 2)
        xs_all.append(float(np.median(xs)) if xs else None)
    cap.release()
    # doplnit chybějící a vyhladit drobné skoky
    known = [x for x in xs_all if x is not None] or [W / 2]
    out, last = [], known[0]
    for x in xs_all:
        x = last if x is None else x
        if abs(x - last) < 70:
            x = last
        out.append(x); last = x
    return out, W, H


def make_chunks(words, max_chars, max_words):
    chunks, cur = [], []
    for w in words:
        txt = " ".join(x["w"] for x in cur + [w])
        if cur and (len(txt) > max_chars or len(cur) >= max_words):
            chunks.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.!?…,:;]$", w["w"]):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return [{"words": c} for c in chunks]


def ass_time(t):
    t = max(0, t)
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def clean(w):
    return w.replace("{", "(").replace("}", ")")


def norm(w):
    return re.sub(r"[^\w]", "", w.lower())


def write_ass(path, chunks, hook, dur, st, zvyraznit=()):
    t, h, v = st["titulky"], st["hook"], st["vystup"]
    zakl = ass_barva(t["barva"])
    mluv = ass_barva(t["mluvene_slovo_barva"])
    zvyr = ass_barva(t["zvyraznene_slovo_barva"])
    zv = {norm(x) for x in zvyraznit}
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {v['sirka']}
PlayResY: {v['vyska']}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{t['font']},{t['velikost']},{zakl},{zakl},{ass_barva(t['obrys_barva'])},&H80000000,0,0,0,0,100,100,0,0,1,{t['obrys']},{t['stin']},2,{t['okraj']},{t['okraj']},{t['od_spodu']},238
Style: Hook,{h['font']},{h['velikost']},{ass_barva(h['barva'])},{ass_barva(h['barva'])},{ass_barva(h['pozadi'], h['pozadi_pruhlednost'])},&HA0000000,0,0,0,0,100,100,0,0,3,22,0,8,{h['okraj']},{h['okraj']},{h['od_vrchu']},238

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def slovo(x, mluvi):
        txt = clean(x["w"].upper() if t["velka_pismena"] else x["w"])
        if x.get("z") or norm(x["w"]) in zv:
            return f"{{\\c{zvyr}&}}{txt}{{\\c{zakl}&}}"
        if mluvi:
            return f"{{\\c{mluv}&}}{txt}{{\\c{zakl}&}}"
        return txt

    lines = []
    if hook:
        # hook jako seznam = víc řádků, druhý a další větším písmem (pointa)
        htxt = clean(hook) if isinstance(hook, str) else \
            clean(hook[0]) + "".join(f"\\N{{\\fs{h['velikost_pointy']}}}{clean(x)}" for x in hook[1:])
        lines.append(f"Dialogue: 1,{ass_time(0)},{ass_time(dur)},Hook,,0,0,0,,{{\\q0}}{htxt}")  # \q0: dlouhý řádek zalomit
    for ci, c in enumerate(chunks):
        ws = c["words"]
        c_end = chunks[ci + 1]["words"][0]["t0"] if ci + 1 < len(chunks) else dur
        c_end = min(c_end, ws[-1]["t1"] + 0.6)
        for i, w in enumerate(ws):
            a = w["t0"]
            b = ws[i + 1]["t0"] if i + 1 < len(ws) else c_end
            if b - a < 0.02:
                continue
            txt = " ".join(slovo(x, j == i) for j, x in enumerate(ws))
            lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{txt}")
    with open(path, "w", encoding="utf-8-sig") as f:
        f.write(head + "\n".join(lines) + "\n")


def cmd_build(spec_path, jen_titulky=False):
    sp = json.load(open(spec_path, encoding="utf-8-sig"))
    sp["src"], sp["out_dir"] = os.path.abspath(sp["src"]), os.path.abspath(sp["out_dir"])  # ffmpeg běží v out_dir
    src, name, od = sp["src"], sp["name"], sp["out_dir"]
    parts = sp.get("parts") or [[sp["start"], sp["end"]]]
    roz = rozlozeni(sp)
    st = nacti_styl(sp, roz)
    os.makedirs(od, exist_ok=True)
    vstupy, segs, casti = plan(sp, st, roz)
    OUT_W, OUT_H = st["vystup"]["sirka"], st["vystup"]["vyska"]
    new_dur = sum(e - s for _, s, e, _ in segs)
    n = len(segs)
    vstup_args = [a for A, B in vstupy for a in ("-ss", f"{A:.3f}", "-to", f"{B:.3f}", "-i", src)]

    def rozdel(typ):
        """split/asplit každého vstupu na jeho úseky; vrátí filtry a štítek každého úseku."""
        g, stitky, c = [], [], [0] * len(vstupy)
        for i in range(len(vstupy)):
            pocet = sum(1 for k, *_ in segs if k == i)
            g.append(f"[{i}:{typ}]{'asplit' if typ == 'a' else 'split'}={pocet}" + "".join(f"[{typ}{i}_{j}]" for j in range(pocet)))
        for k, *_ in segs:
            stitky.append(f"[{typ}{k}_{c[k]}]")
            c[k] += 1
        return g, stitky

    ga, ain = rozdel("a")
    ag = ga + [f"{lab}atrim=start={s}:end={e},asetpts=PTS-STARTPTS,"
               f"afade=t=in:d=0.012,afade=t=out:st={max(0, e - s - 0.012):.3f}:d=0.012[as{i}]"
               for i, ((_, s, e, _), lab) in enumerate(zip(segs, ain))]

    # zvuk hotového reelu (16 kHz mono): z něj titulky i jejich přesné časy
    zvuk = f"{name}.zvuk.wav"
    agraph = os.path.join(od, f"{name}.agraph.txt")
    open(agraph, "w", encoding="utf-8").write(";\n".join(
        ag + ["".join(f"[as{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,aresample=16000[ao]"]))
    run([FFMPEG, "-hide_banner", "-y", *vstup_args, "-vn", "-/filter_complex", os.path.basename(agraph),
         "-map", "[ao]", "-ac", "1", zvuk], cwd=od)
    prompt = (st["whisper_prompt"] + " " + sp.get("prompt", "")).strip()
    tit_path = os.path.join(od, f"{name}.titulky.json")
    if not os.path.exists(tit_path):
        run([WHISPER, "-m", WMODEL, "-f", zvuk, "-l", JAZYK, "-fa", "-t", "6", "-dtw", "large.v3.turbo",
             "--prompt", prompt_arg(prompt), "-ojf", "-of", f"{name}.zvuk", "-np"], cwd=od)
        segs_w, _ = load_segments(os.path.join(od, f"{name}.zvuk.json"), 0)
        words = [w for s in segs_w for w in seg_words(s, 0)]
        for w in words:
            for bad, good in sp.get("fixes", {}).items():
                w["w"] = w["w"].replace(bad, good)
            w["t0"], w["t1"] = w["s"], w["e"]
        chunks = make_chunks(words, st["titulky"]["max_znaku"], st["titulky"]["max_slov"])
        json.dump(chunks, open(tit_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if jen_titulky:  # korektura textu před renderem
        print(json.dumps({"titulky": tit_path, "po_strihu_s": round(new_dur, 2), "rozlozeni": roz}, ensure_ascii=False))
        return
    chunks = json.load(open(tit_path, encoding="utf-8-sig"))
    hl = casy.precasuj(os.path.join(od, zvuk), chunks, prompt, os.path.join(od, "_casy"))
    json.dump(chunks, open(tit_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    zobraz, hl2 = casy.sloucit_kratke(chunks, st["titulky"]["max_znaku"])
    open(os.path.join(od, f"{name}.casy.txt"), "w", encoding="utf-8").write("\n".join(hl + hl2) + "\n")
    ass_name = f"{name}.ass"
    write_ass(os.path.join(od, ass_name), zobraz, sp.get("hook"), new_dur, st, sp.get("zvyraznit", ()))

    gv, vin = rozdel("v")
    if roz == "ctverec":
        import ctverec
        vg, info, skoky, varovani = ctverec.video(src, vstupy, segs, sp, vin, OUT_W, OUT_H)
    else:
        xs, W, H = face_x(src, vstupy[0][0], [(s, e) for _, s, e, _ in segs])
        cw = min(W, int(round(H * OUT_W / OUT_H / 2) * 2))
        vg = [f"{lab}trim=start={s}:end={e},setpts=PTS-STARTPTS,crop={cw}:{H}:{int(min(max(cx - cw / 2, 0), W - cw))}:0,"
              f"scale={OUT_W}:{OUT_H}:flags=lanczos,setsar=1[v{i}]" for i, ((_, s, e, _), lab, cx) in enumerate(zip(segs, vin, xs))]
        info, skoky, varovani = {"orez_x": [int(x) for x in xs]}, None, []
    g = gv + ag + vg
    g.append("".join(f"[v{i}][as{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    g.append(f"[vc]ass={ass_name}[vo]")
    # aresample+asetpts: loudnorm jinak vydá první ~3 s se zmatenými časy paketů (přehrávače hrají šum)
    g.append(f"[ac]loudnorm=I={st['vystup']['hlasitost_lufs']}:TP=-1.5:LRA=11,aresample=48000,asetpts=N/SR/TB[ao]")
    graph = os.path.join(od, f"{name}.graph.txt")
    open(graph, "w", encoding="utf-8").write(";\n".join(g))
    out = f"{name}.mp4"
    run([FFMPEG, "-hide_banner", "-y", *vstup_args, "-/filter_complex", os.path.basename(graph), "-map", "[vo]", "-map", "[ao]",
         "-c:v", "libx264", "-preset", "medium", "-crf", str(st["vystup"]["crf"]), "-maxrate", "14M", "-bufsize", "28M",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], cwd=od)

    # spoje: čas ve videu, odkud kam ve zdroji, skok očí (ctverec); hranice částí ověřené zvukem
    spoje, t = [], 0.0
    for i in range(n - 1):
        t += segs[i][2] - segs[i][1]
        s_ = {"cas": round(t, 2), "zdroj_konec": round(vstupy[segs[i][0]][0] + segs[i][2], 2),
              "zdroj_zacatek": round(vstupy[segs[i + 1][0]][0] + segs[i + 1][1], 2), "mezi_castmi": segs[i][3] != segs[i + 1][3]}
        if skoky:
            s_["skok_oci_px"] = skoky[i]
        spoje.append(s_)
    json.dump(spoje, open(os.path.join(od, f"{name}.spoje.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hr, hl3 = hranice.kontrola(src, casti, st["strih"]["ticho_db"])
    open(os.path.join(od, f"{name}.hranice.txt"), "w", encoding="utf-8").write("\n".join(
        [f"část {h['cast']} {h['kde']:8} {h['zdroj']:9.2f}  pauza {h['pauza_s']:.2f} s{'  POZOR' if h['pozor'] else ''}" for h in hr]
        + hl3) + "\n")
    pozor = varovani + [x for x in hl + hl2 + hl3 if x.startswith("POZOR")]
    pozor += [f"POZOR spoj {s['cas']:.2f} s: oči nenalezeny, skok změř ze snímků" for s in spoje
              if s["mezi_castmi"] and "skok_oci_px" in s and s["skok_oci_px"] is None]
    vysl = {"out": os.path.join(od, out), "rozlozeni": roz, "puvodne_s": round(sum(p1 - p0 for p0, p1 in parts), 1),
            "po_strihu_s": round(new_dur, 1), "strihu": n - 1, **info}
    if skoky:
        vysl["max_skok_oci_mezi_castmi"] = max([s["skok_oci_px"] or 0 for s in spoje if s["mezi_castmi"]] or [0])
    vysl["pozor"] = pozor
    print(json.dumps(vysl, ensure_ascii=False))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "text":
        cmd_text(sys.argv[2], sys.argv[3])
    elif c == "words":
        cmd_words(sys.argv[2], sys.argv[3], sys.argv[4])
    elif c == "build":
        cmd_build(sys.argv[2], "--jen-titulky" in sys.argv)
    else:
        sys.exit(__doc__)
