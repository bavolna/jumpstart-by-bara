#!/usr/bin/env python3
"""
Validace SKILL.md proti pravidlům uploaderu skillů v Claude appce.
Nativní cesta pro Cowork / linuxový sandbox. Ekvivalent pro prostředí bez
Pythonu (Claude Code na Windows) je scripts/validate_skill.js — stejné
kontroly, stejné verdikty, stejné exit kódy.

Použití:
    python3 validate_skill.py <cesta> [další cesty...]

Cesta může být cokoli z toho — skript si sám pozná, co dostal:
    skills/muj-skill/            jedna složka skillu
    skills/muj-skill/SKILL.md    přímo soubor
    skills/                      kontejner → projede všechny skilly uvnitř
    ~/.claude/skills             živá vrstva → najde skilly bez ohledu na to,
                                 jestli leží v kořeni, v synced/ nebo
                                 v synced/<bucket>/ (hloubka až 3)

Rozložení živé vrstvy se NEHÁDÁ a neskládá se glob — cestu dej co nejvýš
a hledání nech na skriptu.

Kontroluje přesně to, na čem upload padá:
  - povinné klíče name + description
  - neznámé klíče ve frontmatteru
  - name: kebab-case, max 64 znaků, bez vadných pomlček
  - description: max 1024 znaků, bez < >
  - compatibility: max 500 znaků
  - právě jeden SKILL.md ve složce skillu
  - BOM na začátku souboru (uploader ho neustojí, PowerShell ho umí zapsat)
Navíc varuje na description nad 90 % stropu a na neshodu názvu složky s name.

Exit 0 = vše prošlo, 1 = aspoň jedna chyba NEBO nebyl nalezen žádný skill.
Nulový nález je vždycky chyba, ne dobrá zpráva — bez toho vypadá špatná
cesta jako zelený audit.
"""

import platform
import re
import sys
from pathlib import Path

ALLOWED = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
DESC_MAX = 1024
NAME_MAX = 64
COMPAT_MAX = 500
WARN_RATIO = 0.9
SKIP_DIRS = {"node_modules", "__pycache__", ".git", ".trash", "evals", ".venv"}
MAX_DEPTH = 3


def delka_utf16(s: str) -> int:
    """Délka v UTF-16 code units — emoji se počítá jako 2, stejně jako v JS.

    Uploader neříká, jestli počítá code pointy nebo UTF-16 jednotky. Bereme
    tu vyšší z obou hodnot: když se spleteme, spleteme se na bezpečnou stranu
    (varování přijde dřív), ne na tu, kde upload spadne. Node verze počítá
    UTF-16 nativně, takže obě verze vrací shodné číslo.
    """
    return len(s.encode("utf-16-le")) // 2


def fold(block: str) -> str:
    """Složí YAML folded scalar (>) na jeden řádek — stejně, jako to udělá parser."""
    out, buf = [], []
    for line in block.split("\n"):
        s = line.strip()
        if not s:
            out.append(" ".join(buf))
            buf = []
            out.append("\n")
        else:
            buf.append(s)
    out.append(" ".join(buf))
    return "".join(out).strip()


def parse_frontmatter(text: str):
    """Vrátí dict klíč → hodnota. Umí plain, kvótované i folded (>) skaláry."""
    m = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return None
    fm, out, key, block = m.group(1), {}, None, []
    for line in fm.split("\n"):
        top = re.match(r"^([A-Za-z0-9_-]+):(.*)$", line)
        if top and not line.startswith((" ", "\t")):
            if key is not None:
                out[key] = fold("\n".join(block))
            key, rest = top.group(1), top.group(2).strip()
            block = []
            if rest in (">", "|", ">-", "|-", ""):
                continue
            out[key] = rest.strip("'\"")
            key = None
        elif key is not None:
            block.append(line)
    if key is not None:
        out[key] = fold("\n".join(block))
    return out


def pocet_skill_md(root: Path) -> int:
    """Kolik SKILL.md je ve stromu skillu (pomocné složky se nepočítají)."""
    n = 0
    for p in root.rglob("SKILL.md"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts[:-1]):
            continue
        n += 1
    return n


def najdi_skilly(cesta: Path, depth: int = 0):
    """Vrátí složky skillů. Cesta smí být skill, kontejner i kořen živé vrstvy."""
    if cesta.name == "SKILL.md":
        return [cesta.parent]
    if not cesta.is_dir():
        return []
    if (cesta / "SKILL.md").is_file():
        return [cesta]
    if depth >= MAX_DEPTH:
        return []
    nalez = []
    try:
        deti = sorted(p for p in cesta.iterdir() if p.is_dir())
    except PermissionError:
        return []
    for d in deti:
        if d.name in SKIP_DIRS:
            continue
        nalez.extend(najdi_skilly(d, depth + 1))
    return nalez


def validate(root: Path):
    errs, warns, delka = [], [], 0

    pocet = pocet_skill_md(root)
    if pocet != 1:
        return [f"SKILL.md nalezen {pocet}×, uploader chce právě 1"], warns, delka

    raw = (root / "SKILL.md").read_bytes().decode("utf-8", errors="replace")
    if raw.startswith("\ufeff"):
        return ["soubor začíná BOM — ulož ho jako UTF-8 bez BOM "
                "(PowerShell: Set-Content -Encoding utf8NoBOM)"], warns, delka

    fm = parse_frontmatter(raw.replace("\r\n", "\n"))
    if fm is None:
        return ["chybí nebo je rozbitý YAML frontmatter"], warns, delka

    unknown = sorted(set(fm) - ALLOWED)
    if unknown:
        errs.append(f"nepovolené klíče ve frontmatteru: {', '.join(unknown)}")

    name = (fm.get("name") or "").strip()
    if not name:
        errs.append("chybí 'name'")
    else:
        if not re.match(r"^[a-z0-9-]+$", name):
            errs.append(f"name '{name}' není kebab-case (malá písmena, číslice, pomlčky)")
        if name.startswith("-") or name.endswith("-") or "--" in name:
            errs.append(f"name '{name}' nesmí začínat/končit pomlčkou ani mít dvě za sebou")
        if delka_utf16(name) > NAME_MAX:
            errs.append(f"name má {delka_utf16(name)} znaků, max {NAME_MAX}")
        if name != root.name:
            warns.append(f"název složky '{root.name}' se neshoduje s name '{name}' "
                         f"— zip musí mít v kořeni složku se jménem skillu")

    desc = (fm.get("description") or "").strip()
    delka = delka_utf16(desc)
    if not desc:
        errs.append("chybí 'description'")
    else:
        if "<" in desc or ">" in desc:
            errs.append("description obsahuje < nebo > (uploader odmítne)")
        if delka > DESC_MAX:
            errs.append(f"description má {delka} znaků, max {DESC_MAX} — zkrať o {delka - DESC_MAX}")
        elif delka > DESC_MAX * WARN_RATIO:
            warns.append(f"description má {delka} znaků ({round(100 * delka / DESC_MAX)} % stropu) "
                         f"— do limitu {DESC_MAX} zbývá {DESC_MAX - delka}")

    compat = (fm.get("compatibility") or "").strip()
    if compat and delka_utf16(compat) > COMPAT_MAX:
        errs.append(f"compatibility má {delka_utf16(compat)} znaků, max {COMPAT_MAX}")

    return errs, warns, delka


def main(argv):
    cile = [Path(a).expanduser() for a in argv] or [Path(".")]
    skilly = []
    for c in cile:
        if not c.exists():
            print(f"✗ cesta neexistuje: {c}")
            return 1
        for s in najdi_skilly(c.resolve()):
            if s not in skilly:
                skilly.append(s)

    if not skilly:
        print("✗ Na zadané cestě není žádný skill (složka se SKILL.md).")
        print("  Nulový nález je špatná cesta, ne zelený audit — zkus cestu o úroveň výš,")
        print("  třeba ~/.claude/skills nebo kořen repa. Hledá se do hloubky 3.")
        return 1

    skilly.sort(key=lambda p: p.name)
    chyb = varov = 0
    for s in skilly:
        errs, warns, delka = validate(s)
        if errs:
            chyb += 1
            print(f"✗ {s.name}")
            for e in errs:
                print(f"    CHYBA: {e}")
        elif warns:
            varov += 1
            print(f"! {s.name}  (description {delka})")
            for w in warns:
                print(f"    POZOR: {w}")
        else:
            print(f"✓ {s.name}  (description {delka})")

    print(f"\nzkontrolováno: {len(skilly)} · varování: {varov} · chybných: {chyb}")
    print(f"validátor: validate_skill.py (Python {platform.python_version()})")
    return 1 if chyb else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
