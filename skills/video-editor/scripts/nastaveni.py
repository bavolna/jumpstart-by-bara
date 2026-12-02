"""Cesty k programům a styl reelů. Sdílí je všechny skripty skillu.

Nástroje (ffmpeg, whisper.cpp, modely, venv) leží mimo skill v jedné složce:
  1. proměnná prostředí VIDEO_NASTROJE, nebo
  2. <pracovní složka>\\nastroje, kde pracovní složka je proměnná CLAUDE_PRACE, nebo
  3. podsložka nastroje ve složce, odkud skript běží.
ffmpeg: složka VIDEO_FFMPEG, jinak PATH, jinak instalace winget (Gyan.FFmpeg).
Styl: config/styl.json ve skillu, přes něj <nástroje>\\styl.json (vlastní styl člověka), nakonec klíč "styl" ve spec.json. Jazyk řeči pro whisper: "whisper_jazyk" tamtéž.
Import sníží prioritu procesu. python nastaveni.py <příkaz> spustí příkaz s nižší prioritou.
"""
import copy, ctypes, glob, json, os, re, shutil, subprocess, sys

sys.stderr.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")  # jinak cp1250: Bash čte rozbitou diakritiku, znak mimo cp1250 skript shodí
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _nizsi_priorita():
    """Ostatní programy a ovládání mají přednost před střihem. ffmpeg a whisper zdědí prioritu po skriptu."""
    if os.name != "nt":
        return
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = ctypes.c_void_p  # bez typů se 64bitový handle ořízne
    k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_ulong)
    k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)  # BELOW_NORMAL_PRIORITY_CLASS


_nizsi_priorita()


def _uzivatelska_promenna(jmeno):
    """Proměnná nastavená pro uživatele platí až v nově spuštěné appce; do té doby ji přečte z registru."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return os.path.expandvars(winreg.QueryValueEx(k, jmeno)[0])
    except (ImportError, OSError):
        return None


def _nastroje():
    d = os.environ.get("VIDEO_NASTROJE") or _uzivatelska_promenna("VIDEO_NASTROJE")
    if d:
        return d
    p = os.environ.get("CLAUDE_PRACE") or _uzivatelska_promenna("CLAUDE_PRACE")
    return os.path.join(p or os.getcwd(), "nastroje")


NASTROJE = _nastroje()


def _ffbin(exe):
    d = os.environ.get("VIDEO_FFMPEG") or _uzivatelska_promenna("VIDEO_FFMPEG")  # složka bin, když je v PATH starý ffmpeg
    if d:
        return os.path.join(d, exe + ".exe")
    p = shutil.which(exe)
    if p:
        return p
    hits = sorted(glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages",
                                         "Gyan.FFmpeg*", "*", "bin", exe + ".exe")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", p)])  # ffmpeg-10 > ffmpeg-9
    return hits[-1] if hits else exe


FFMPEG = _ffbin("ffmpeg")
FFPROBE = _ffbin("ffprobe")
WHISPER = os.path.join(NASTROJE, "whisper", "Release", "whisper-cli.exe")
WMODEL = os.path.join(NASTROJE, "modely", "ggml-large-v3-turbo.bin")
YUNET = os.path.join(NASTROJE, "modely", "face_detection_yunet_2023mar.onnx")


def _merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            _merge(a[k], v)
        else:
            a[k] = v
    return a


STYL_CLOVEKA = os.path.join(NASTROJE, "styl.json")  # vlastní styl člověka mimo skill (skill z marketplace se při aktualizaci přepíše)


def _zakladni_styl():
    """config/styl.json ze skillu, přes něj styl.json ve složce nástrojů, když existuje (jen změněné klíče)."""
    s = json.load(open(os.path.join(SKILL, "config", "styl.json"), encoding="utf-8-sig"))
    if os.path.isfile(STYL_CLOVEKA):
        _merge(s, json.load(open(STYL_CLOVEKA, encoding="utf-8-sig")))
    return s


def styl(spec=None, rozlozeni=None):
    """Základní styl (skill + styl člověka), přes něj výchozí hodnoty rozložení ("rozlozeni"), nakonec klíč "styl" ze spec.json."""
    s = _zakladni_styl()
    vrstvy = s.pop("rozlozeni", {})
    if rozlozeni:
        _merge(s, vrstvy.get(rozlozeni, {}))
    return _merge(s, copy.deepcopy((spec or {}).get("styl", {})))


JAZYK = _zakladni_styl().get("whisper_jazyk", "cs")


def prompt_arg(text):
    """Text pro --prompt. whisper-cli čte argumenty v kódování Windows, ale prompt bere jako UTF-8."""
    return text.encode("utf-8").decode("mbcs") if os.name == "nt" else text


def ass_barva(hexrgb, pruhlednost=0.0):
    """#RRGGBB -> &HAABBGGRR (ASS)."""
    h = hexrgb.lstrip("#").upper()
    a = int(round(max(0.0, min(1.0, pruhlednost)) * 255))
    return f"&H{a:02X}{h[4:6]}{h[2:4]}{h[0:2]}"


def kontrola():
    """Vypíše, co chybí. python nastaveni.py"""
    ok = sestrih = True
    for n, p in [("ffmpeg", FFMPEG), ("ffprobe", FFPROBE), ("whisper-cli", WHISPER), ("model whisper", WMODEL), ("YuNet", YUNET)]:
        e = os.path.isfile(p)
        ok &= e
        if n in ("ffmpeg", "ffprobe"):
            sestrih &= e
        print(f"{'OK ' if e else 'CHYBÍ'} {n}: {p}")
    if os.path.isfile(FFMPEG):
        v = subprocess.run([FFMPEG, "-version"], capture_output=True, text=True).stdout.split("\n")[0]
        m = re.search(r"version [nN]?(\d+)", v)
        if "version N-" not in v and (not m or int(m.group(1)) < 7):  # reel.py potřebuje -/filter_complex; N- = nightly
            ok = sestrih = False
            print(f"CHYBÍ ffmpeg 7+ (je: {v})")
    for m in ("numpy", "cv2"):
        try:
            __import__(m)
            print(f"OK  python modul {m}")
        except ImportError:
            ok = sestrih = False
            print(f"CHYBÍ python modul {m} (spouštěj přes venv v {NASTROJE}\\venv)")
    print(f"{'OK ' if os.path.isfile(STYL_CLOVEKA) else '-- '} vlastní styl člověka: {STYL_CLOVEKA}{'' if os.path.isfile(STYL_CLOVEKA) else ' (není, platí výchozí)'}")
    if ok:
        print("VŠE PŘIPRAVENO")
    elif sestrih:
        print("PRO SESTŘIH ZE ZÁBĚRŮ PŘIPRAVENO (strih.py, arch.py, nahled.py); pro reely s titulky chybí whisper nebo modely, viz recepty/instalace.md")
    else:
        print("NĚCO CHYBÍ, viz recepty/instalace.md")
    return ok


if __name__ == "__main__":
    if sys.argv[1:]:  # nastaveni.py <ffmpeg> ...: přímý příkaz z receptu s nižší prioritou
        raise SystemExit(subprocess.run(sys.argv[1:]).returncode)
    raise SystemExit(0 if kontrola() else 1)
