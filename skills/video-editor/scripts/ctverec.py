"""Rozložení „ctverec“ pro záznam na šířku pod 1080p (720p z YouTube, Zoom): výřez na výšku by byl zvětšený 2,7×.

Čtverec kolem očí (strana = výška záznamu) se zvětší na šířku výstupu (720p: 1,5×) a stojí uprostřed, za ním je
rozmazaný tentýž záběr. Háček nad čtvercem, titulky pod bradou (výchozí hodnoty v config/styl.json, "rozlozeni").
Výřez je jeden na část, podle mediánu očí v části. "zarovnat_x" (výchozí ano, ve specu false = vypnout) posune
výřez další části tak, aby oči na spoji zůstaly vodorovně na stejném místě obrazovky; medián očí části zůstane
aspoň 150 px (u 720p) od okraje čtverce. Svisle to nejde, čtverec má plnou výšku záznamu.
Volá ho reel.py build (spec "rozlozeni": "ctverec", u záznamu na šířku pod 1080p sám). Ověřeno na záznamu
živého vysílání v 720p.
"""
import numpy as np

from nastaveni import YUNET


def oci(src, t_list):
    """Střed očí (x, y) ve zdroji v zadaných časech; None, když obličej nenajde."""
    import cv2
    cap = cv2.VideoCapture(src)
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    det = cv2.FaceDetectorYN.create(YUNET, "", (W, H), 0.7)
    out = []
    for t in t_list:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        f = None
        if ok:
            _, faces = det.detect(fr)
            if faces is not None and len(faces):
                f = max(faces, key=lambda f: f[2] * f[3])
        out.append(None if f is None else ((f[4] + f[6]) / 2, (f[5] + f[7]) / 2))
    cap.release()
    return out, W, H


def video(src, vstupy, segs, sp, stitky, OUT_W, OUT_H):
    """Filtry obrazu pro každý úsek (výstup [v{i}]), výřezy čtverce a skok očí na každém spoji (px na obrazovce).
    segs = [(vstup, s, e, část)], v tomhle rozložení má každá část vlastní vstup."""
    crop_x, oci_seg, med_x, varovani = [], [], [], []
    W = H = 0
    for i, (A, B) in enumerate(vstupy):
        moje = [(s, e) for k, s, e, _ in segs if k == i]
        ts = [A + t for s, e in moje for t in np.linspace(s, e, num=max(2, min(5, int((e - s) / 0.8) + 1)))]
        body, W, H = oci(src, ts)
        strana = H
        xs = [b[0] for b in body if b]
        cx = float(np.median(xs)) if xs else W / 2
        if xs and (max(xs) - min(xs)) > 260 * strana / 720:
            varovani.append(f"POZOR část {i + 1}: oči se v části posouvají o {max(xs) - min(xs):.0f} px")
        crop_x.append(int(min(max(cx - strana / 2, 0), W - strana)))
        kraje, _, _ = oci(src, [A + t for s, e in moje for t in (s + 0.04, e - 0.04)])  # oči na krajích úseků
        oci_seg += [(kraje[2 * j], kraje[2 * j + 1]) for j in range(len(moje))]
        med_x.append(cx)
    STRANA, FG = H, OUT_W
    FG_Y = (OUT_H - FG) // 2
    POZADI_W = int(H * OUT_W / OUT_H / 2) * 2   # výřez pro rozmazané pozadí (9:16 z výšky záznamu)
    okraj = round(150 * STRANA / 720)

    if sp.get("zarovnat_x", True):
        prvni = [sum(1 for k, *_ in segs if k < i) for i in range(len(vstupy))]
        for i in range(1, len(vstupy)):
            a, b = oci_seg[prvni[i] - 1][1], oci_seg[prvni[i]][0]
            if a is None or b is None:
                continue
            chci = b[0] - (a[0] - crop_x[i - 1])
            lo, hi = max(0, med_x[i] - (STRANA - okraj)), min(W - STRANA, med_x[i] - okraj)
            crop_x[i] = int(min(max(chci, lo), hi)) if lo <= hi else crop_x[i]

    g = []
    for i, ((k, s, e, _), lab) in enumerate(zip(segs, stitky)):
        x = crop_x[k]
        xb = int(min(max(x + STRANA / 2 - POZADI_W / 2, 0), W - POZADI_W))
        g.append(f"{lab}trim=start={s}:end={e},setpts=PTS-STARTPTS,split=2[f{i}][b{i}]")
        g.append(f"[b{i}]crop={POZADI_W}:{H}:{xb}:0,scale={OUT_W // 4}:{OUT_H // 4},gblur=sigma=12,scale={OUT_W}:{OUT_H},"
                 f"eq=brightness=-0.10:saturation=0.85[bb{i}]")
        g.append(f"[f{i}]crop={STRANA}:{STRANA}:{x}:{(H - STRANA) // 2},scale={FG}:{FG}:flags=lanczos[ff{i}]")
        g.append(f"[bb{i}][ff{i}]overlay=0:{FG_Y},setsar=1[v{i}]")

    sc = FG / STRANA

    def na_obrazovku(b, k):
        return None if b is None else ((b[0] - crop_x[k]) * sc, (b[1] - (H - STRANA) // 2) * sc + FG_Y)

    skoky = []
    for i in range(len(segs) - 1):
        a, b = na_obrazovku(oci_seg[i][1], segs[i][0]), na_obrazovku(oci_seg[i + 1][0], segs[i + 1][0])
        skoky.append(None if (a is None or b is None) else round(float(np.hypot(a[0] - b[0], a[1] - b[1]))))
    return g, {"orez_x": crop_x}, skoky, varovani
