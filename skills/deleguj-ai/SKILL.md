---
name: deleguj-ai
description: "Předání práce s velkými texty jiné AI, hlavně Gemini přes příkazovou řádku (Antigravity CLI, nástupce Gemini CLI), aby Claude šetřil vlastní limit a kontext: dlouhé dokumenty, pravidla her, PDF, přepisy, rešerše na webu. Drží, kdy delegovat a kdy ne, instalaci a přihlášení na Windows, zadání přes soubor s výstupem do souboru, povinné ověření výsledku proti zdroji a co do jiné AI nikdy neposílat. Použij sám, kdykoli je před tebou čtení, shrnutí nebo prohledání dlouhého textu, hledání citací nebo rešerše na webu. Dál když člověk řekne „nech to udělat Gemini“, „pošli to na Gemini“, „deleguj to“, „ať to přečte jiná AI“, „šetři limit“, „shrň mi tenhle dlouhý dokument“, „najdi v pravidlech, jak se hraje X“, „projdi to PDF“, „nainstaluj Gemini“, „přihlas Gemini“, „zeptej se GPT“, „druhý názor od jiné AI“. Recepty: velky-text, reserse-na-webu, druhy-nazor."
---

# Deleguj AI

Ty (Claude) jsi dirigent: rozhoduješ, zadáváš, kontroluješ a mluvíš s člověkem.
Těžké čtení posíláš pomocníkovi, který nebere z limitu Claude předplatného
a unese delší text než ty. Hlavní pomocník je **Gemini** přes příkazovou řádku.

Níž se mluví o **člověku**: to je ten, pro koho pracuješ.

**Skill přichází z marketplace Jumpstart by Bara**, takže jeho soubory neupravuj
(při aktualizaci by se změna ztratila). Novou past nebo zkušenost člověka zapiš
do jeho `~/.claude/CLAUDE.md` (sekce Deleguj AI, řádek Pasti) a řekni mu, ať dá
vědět autorce (Issues v repu `bavolna/jumpstart-by-bara`).

## Nastavení (vyplní se při prvním použití)

Nastavení člověka leží v jeho `~/.claude/CLAUDE.md` (na Windows
`%USERPROFILE%\.claude\CLAUDE.md`) v sekci **„Deleguj AI“**, jeden řádek na položku:

| Položka | Hodnota |
|---|---|
| Počítač, kde je pomocník nainstalovaný | _nevyplněno_ (`$env:COMPUTERNAME`, u sdíleného počítače i `$env:USERNAME`) |
| Program Gemini (plná cesta k `agy.exe`) | _nevyplněno_ |
| Google účet, kterým je Gemini přihlášené | _nevyplněno_ (jen čí je, ne heslo) |
| Soubor s oprávněními (`settings-cteni-webu.json`) | _nevyplněno_ |
| Pracovní složka pro Gemini | _nevyplněno_ (`<pracovní složka>\temp\gemini-prace`) |
| Výchozí model | _nevyplněno_ (podle výpisu `models`) |
| Codex (volitelné) | _nevyplněno_ (nepoužívá se / přihlášený účtem člověka) |
| Vlastní kopie `gemini.ps1` (volitelné) | jen když se skript musel upravit (`nastroje/gemini.md`) |
| Pasti | vlastní zkušenosti člověka navíc k `pasti.md`, jedna věta na past |

**Když sekce chybí nebo v ní chybí program Gemini či soubor s oprávněními, začni
prvním nastavením** (`nastroje/gemini.md`, sekce První nastavení) a teprve pak
dělej, oč člověk žádá. Hodnoty zapiš do té sekce v `~/.claude/CLAUDE.md`
(soubor založ, když neexistuje; co v něm je, nepřepisuj).

Cesty nepiš natvrdo: `<pracovní složka>` je složka, kde se zakládají session
(na sdíleném počítači leží v uživatelském profilu člověka), `<složka skillu>`
je složka tohohle skillu (cesta tohohle `SKILL.md`, „Base directory for this skill“).

## Kde běžíš

Pomocník běží jen na počítači z Nastavení (máš PowerShell a disk `C:\`
a `$env:COMPUTERNAME` sedí). Na jiném počítači, v cloudu a na mobilu tenhle
skill nepoužívej a práci udělej sám, nebo řekni, že čeká na počítač.

## Kdy delegovat a kdy ne

| Úloha | Kdo | Recept |
|---|---|---|
| shrnutí, hledání a citace v dlouhém dokumentu, pravidlech hry, PDF, přepisu; porovnání víc dokumentů | Gemini | `recepty/velky-text.md` |
| rešerše na webu, hledání zdrojů | Gemini | `recepty/reserse-na-webu.md` |
| druhý názor na text | Gemini (nebo Codex) | `recepty/druhy-nazor.md` |
| rozhovor s člověkem, rozhodování, zápis kamkoli, práce v prohlížeči, finální kontrola | ty | — |

**Deleguj**, když je úloha hodně čtení a málo psaní, nevyžaduje rozhovor
s člověkem ani zápis do ostrého systému a text smí k jiné AI (sekce níž).

**Nedeleguj:**

- krátké věci (pár odstavců nebo stran): předání a kontrola stojí víc, než ušetří,
- úlohy, kde je výstup stejně dlouhý jako vstup a musí být slovo od slova věrný
  (přepsání celého textu): Gemini umí při dlouhém výstupu zopakovat nebo vynechat
  blok a bez strojové kontroly věrnosti se to nepozná (`pasti.md`),
- cokoli, co výsledek rovnou zapisuje nebo odesílá,
- texty, které k jiné AI nesmí.

## Co do jiné AI nikdy neposílat

1. **Hesla, klíče, tokeny** a soubory, kde leží. Pomocník má čtení těch míst
   zakázané v oprávněních (`nastroje/gemini.md`), přesto je do zadání ani do
   pracovní složky nedávej.
2. **Osobní údaje cizích lidí** (jména s kontakty, adresy, rodná čísla, zdraví,
   peníze, soukromé zprávy). Před předáním je z textu vyjmi, nebo práci udělej sám.
3. **Důvěrné podklady** (smlouvy, pracovní dokumenty klienta nebo zaměstnavatele,
   cokoli pod mlčenlivostí) jen po výslovném souhlasu člověka v chatu, pro
   konkrétní dokument. Souhlas z minula se nepřenáší.
4. **Jen na účet člověka.** Na sdílený nebo cizí účet (firemní, půjčený) jdou
   jen texty, které smí vidět majitel toho účtu.

Když si nejsi jistý, do které skupiny text patří, zeptej se dřív, než ho pošleš.

## Pravidla

1. **Výstup jiného modelu je podklad, ne pravda.** Než s ním pracuješ nebo ho
   podáš dál: citace porovnej se zdrojem doslova (`scripts/over-citace.mjs`),
   čísla a tvrzení, na kterých něco stojí, najdi ve zdroji sám, odkazy otevři
   (Gemini si URL vymýšlí). U shrnutí zkontroluj namátkou aspoň tři místa
   z různých částí dokumentu, včetně konce.
2. **Pomocník nic nezapisuje a nespouští.** Gemini volej jen přes
   `scripts/gemini.ps1` se souborem oprávnění; holé volání bez něj ne.
   Výsledek zapisuješ ty, po kontrole.
3. **Oprávnění pomocníka nerozšiřuješ sám.** Povolit mu příkazy, zápis nebo
   konektor rozhoduje člověk.
4. **Řekni, kdo co dělal.** Člověk o delegování nemusí vědět předem, ve výsledku
   ale napiš, co dělalo Gemini a co jsi ověřil ty.
5. **Když pomocník selže** (limit, filtr, prázdná odpověď), nic neobcházej,
   udělej práci sám a past zapiš člověku do `~/.claude/CLAUDE.md` (sekce Deleguj AI).
6. **Přihlašuje se člověk**, v prohlížeči nebo v samostatném okně PowerShellu
   mimo appku. Klíče a tokeny nikdy do chatu ani do terminálu v appce.

## Soubory skillu

- `nastroje/gemini.md` — první nastavení, přihlášení, volání, oprávnění.
- `nastroje/codex.md` — volitelný druhý pomocník (jen s vlastním účtem člověka).
- `recepty/` — postupy pro jednotlivé úlohy.
- `pasti.md` — co se pokazilo a jak se tomu vyhnout (vlastní pasti člověka jsou v jeho `CLAUDE.md`).
- `scripts/gemini.ps1` — volání Gemini bez okna s oprávněními.
- `scripts/settings-cteni-webu.vzor.json` — vzor oprávnění (smí číst web
  a soubory, nesmí příkazy, zápis ani citlivá místa).
- `scripts/over-citace.mjs` — ověří, že citace jsou ve zdroji doslova.

## Historie

- **v1.3** (2. 12. 2026) — skill přichází z marketplace Jumpstart by Bara: nastavení a vlastní pasti člověka se zapisují do `~/.claude/CLAUDE.md` (sekce Deleguj AI), ne do kopie skillu; skripty se volají ze složky skillu.
  🔎 3 kola review (společně pro čtyři převzaté skilly), čisté třetí. Opravilo: pokyny k zápisu do souborů skillu (pasti, skript, zdroje, styl) přesměrované do CLAUDE.md člověka a jeho složky nástrojů.
- **v1.2** (28. 11. 2026) — podle prvního ostrého použití: program se po instalaci přes winget jmenuje `agy.exe`, instalace je popsaná příkazem, přihlášení jde bez desktopové appky, na varování o zamítnutých akcích se nespoléhá.
- **v1.1** (28. 11. 2026) — oprávnění popsaná podle toho, kde leží datová složka, bez pevné cesty.
- **v1.0** (28. 11. 2026) — první obecná verze pro Jumpstart. Vznikla zobecněním
  skillu, který Bára používá u sebe: zůstalo Gemini přes příkazovou řádku,
  práce s velkým textem, rešerše, druhý názor a volitelný Codex.
