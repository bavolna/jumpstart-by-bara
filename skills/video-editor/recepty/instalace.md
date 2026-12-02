# Recept: instalace nástrojů (Windows)

Jednou na počítač. **Stažení a instalace jen se souhlasem člověka**: u každé
položky řekni, co to je, odkud a jak je to velké, a počkej na „ano“. Jdi krok
po kroku a po každém ověř, že se povedl. Všechno jsou volně dostupné programy
(open source), nic se neplatí.

Cíl je jedna složka nástrojů mimo repo se skilly, v pracovní složce člověka:

```
<pracovní složka>\nastroje\
  whisper\Release\whisper-cli.exe   (+ jeho DLL)
  modely\ggml-large-v3-turbo.bin
  modely\face_detection_yunet_2023mar.onnx
  venv\                             (Python s numpy a opencv-python)
```

Pracovní složku určil člověk při prvním nastavení a je v proměnné `CLAUDE_PRACE`
(`[Environment]::GetEnvironmentVariable('CLAUDE_PRACE','User')`). Skripty hledají
nástroje v `<pracovní složka>\nastroje`. Když proměnná není nastavená, zeptej se
člověka, kde pracovní složku má, a nic nezakládej naslepo.

**Když mají nástroje ležet jinde**, nastav proměnnou `VIDEO_NASTROJE` na plnou
cestu ke složce nástrojů:
`[Environment]::SetEnvironmentVariable('VIDEO_NASTROJE', '<cesta>', 'User')`.
Skripty si ji přečtou hned, i v běžící session. Nikdy nepoužívej nástroje ze složky,
která patří jinému uživateli počítače; nainstaluj je znovu pro svého člověka.

Pracovní složku i složku nástrojů zapiš do Nastavení (SKILL.md, sekce Nastavení).

## 0. Co už na počítači je

```powershell
winget --version
py -0
Get-CimInstance Win32_VideoController | Select-Object Name
```

- `winget` chybí (starší Windows 10) → člověk nainstaluje „Instalační program
  aplikací“ z Microsoft Storu, nebo se programy stáhnou z jejich webů ručně.
- Grafická karta **NVIDIA** → whisper ve verzi pro CUDA, přepis hodiny záznamu
  zhruba 20–25 min. Jiná nebo žádná → verze pro procesor, přepis je pomalejší
  než délka záznamu. **Sestřih ze záběrů bez mluvení grafickou kartu ani whisper
  nepotřebuje**, jede všude.
- Výsledek zapiš do Nastavení (řádek Grafická karta NVIDIA).

## 1. Co je potřeba pro který recept

| Nástroj | sestrih-ze-zaberu | reels-z-videa a titulky |
|---|---|---|
| ffmpeg | ano | ano |
| Python + venv (numpy, opencv-python) | ano | ano |
| whisper.cpp + model | ne (jen ke zjištění, jestli se ve videu mluví) | ano |
| YuNet (detekce obličeje) | ne | ano |

Kdo bude dělat jen sestřihy bez mluvení, může kroky 4–6 odložit. `nastaveni.py`
pak hlásí `CHYBÍ` u whisperu a modelů a na konci `PRO SESTŘIH ZE ZÁBĚRŮ PŘIPRAVENO`;
`strih.py`, `arch.py` a `nahled.py` jedou i tak. Co je nainstalované, zapiš do
Nastavení (řádek Nainstalováno pro).

## 2. ffmpeg (aspoň verze 7, plná sestava)

`winget install Gyan.FFmpeg`. Skripty ho najdou v PATH nebo v instalaci winget.
Odmítne-li `nastaveni.py` starší ffmpeg z PATH, nastav proměnnou `VIDEO_FFMPEG`
na složku `bin` nového.

## 3. Python 3.12 a venv

`winget install Python.Python.3.12 --scope machine` (ne z Microsoft Storu), pak:

```powershell
py -3.12 -m venv "<nástroje>\venv"
& "<nástroje>\venv\Scripts\pip.exe" install numpy opencv-python
```

## 4. whisper.cpp

Vydání z `github.com/ggml-org/whisper.cpp/releases`: s kartou NVIDIA sestava
`cublas` (CUDA), jinak sestava pro procesor (`bin-x64`). Stažení je soubor
z internetu: řekni člověku název, zdroj a velikost a počkej na souhlas. Rozbal
do `<nástroje>\whisper\` tak, aby vznikl `whisper\Release\whisper-cli.exe`
(když zip má jinou strukturu, složku přejmenuj; `whisper-cli.exe` a DLL musí
ležet spolu).

## 5. Model pro přepis

`ggml-large-v3-turbo.bin` z `huggingface.co/ggerganov/whisper.cpp` (asi 1,6 GB)
do `<nástroje>\modely\`.

## 6. YuNet (detekce obličeje)

`face_detection_yunet_2023mar.onnx` z `github.com/opencv/opencv_zoo`
(`models/face_detection_yunet`) do `<nástroje>\modely\`. Stahuj surový soubor
(tlačítko Download; je v Git LFS): má asi 230 kB. Pár set bajtů = jen odkaz LFS,
stáhni znovu.

## 7. Kontrola

`<nástroje>\venv\Scripts\python.exe <skill>\scripts\nastaveni.py` → `VŠE PŘIPRAVENO`,
nebo při odložených krocích 4–6 `PRO SESTŘIH ZE ZÁBĚRŮ PŘIPRAVENO`.

Pak krátká zkouška na čemkoli, co člověk má (video z telefonu):
`PY S\arch.py <video> <pracovní složka>\temp\arch.jpg 0-20/4` a arch si prohlédni.

## Když se něco zadrhne

- Nic kromě ffmpeg z wingetu nepatří do `AppData` ani do synchronizované složky.
  Claude appka z Microsoft Storu zápisy do `AppData` přesměrovává jen pro sebe,
  takže co tam nainstaluje appka, terminál mimo ni nevidí (a naopak).
- Nevidí-li session ffmpeg, který je prokazatelně nainstalovaný: zkopíruj jeho `bin`
  do `<nástroje>\ffmpeg\bin` a nastav na ni `VIDEO_FFMPEG`. Python nainstalovaný
  do `AppData` přeinstaluj s `--scope machine`.
- `winget` chce potvrdit podmínky nebo oprávnění správce: to potvrzuje člověk.

## Po instalaci

Zapiš do Nastavení (SKILL.md, sekce Nastavení: `~/.claude/CLAUDE.md`, sekce
Video editor) pracovní složku, složku nástrojů, grafickou kartu, pro co je
nainstalováno a co se při instalaci zadrhlo.
