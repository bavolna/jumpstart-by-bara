---
name: video-editor
description: "Střih videa přímo na počítači (Windows): krátká videa na výšku 9:16 (Reels, Shorts, TikTok, reklamy) z dlouhého mluveného záznamu s titulky slovo po slově, a sestřihy ze záběrů bez mluvení (unboxing, výlet, prostředí) se zrychlením, fotkami, přechody a hudbou. Při prvním použití nainstaluje nástroje a zapíše si Nastavení. Použij, když člověk řekne „sestříhej tyhle záběry“, „udělej z toho reel“, „udělej z videa reelska“, „nastříhej reels“, „najdi v záznamu silné momenty“, „udělej minutáž videa“, „dej pod video hudbu“, „přidej přechod“, „dej tam stmívání“, „otoč video“, „zkrať ten reel“, „tohle je moc rychlé“, „oprav titulek“, „titulky nesedí na řeč“, „posuň střih“, „udělej verzi bez háčku“, „zvýrazni slovo v titulcích“, „změň styl titulků“, „změň barvu titulků“, „nainstaluj nástroje na střih“, nebo pošle videa či odkaz na složku s videi k sestříhání. Recepty: instalace, sestrih-ze-zaberu, reels-z-videa, upravy-reelu, styl-titulku."
---

# Video editor

Stříhá video přímo na počítači, bez online služeb:

- **Sestřih ze záběrů bez mluvení** (unboxing, výlet, prostředí) → reel 9:16: úseky
  různou rychlostí, fotky s přiblížením, předěly, přechody, otočení, hudba.
- **Reels z dlouhého mluveného videa** (přednáška, webinář, rozhovor) → krátká videa
  9:16 s titulky slovo po slově, s háčkem nahoře nebo bez něj.

Výstupem jsou hotová MP4 1080 × 1920 a jejich malé mobilní náhledy ke kontrole.

Níž se mluví o **člověku**: to je ten, pro koho stříháš. Jméno a oslovení máš
v sekci Nastavení.

Všechno běží skripty ve složce `scripts/` tohohle skillu. Cesta ke skriptům =
„Base directory for this skill“ + `\scripts`. Spouštěj je vždy pythonem z venv
nástrojů (`<nástroje>\venv\Scripts\python.exe`), protože potřebují OpenCV.
V receptech je to `PY`, složka skriptů `S`.

**Jen na počítači s Windows** (session v Claude appce, záložka Code). Z cloudu,
Coworku nebo z mobilu bez session na počítači stříhat nejde: řekni to a počkej
na počítač.

## Nastavení (vyplní se při prvním použití)

Skill přichází z marketplace Jumpstart by Bara, takže do jeho souborů nic
nezapisuj (při aktualizaci by se změna ztratila). Nastavení člověka leží v jeho
`~/.claude/CLAUDE.md` (na Windows `%USERPROFILE%\.claude\CLAUDE.md`) v sekci
**„Video editor“**, jeden řádek na položku (soubor založ, když neexistuje; co
v něm je, nepřepisuj):

| Položka | Hodnota |
|---|---|
| Jméno a oslovení člověka | _nevyplněno_ |
| Pracovní složka | _nevyplněno_ (z proměnné `CLAUDE_PRACE`; když není nastavená, zeptej se člověka) |
| Složka nástrojů | _nevyplněno_ (`<pracovní složka>\nastroje`) |
| Nainstalováno pro | _nevyplněno_ (jen sestřih ze záběrů / i reely s titulky) |
| Grafická karta NVIDIA | _nevyplněno_ (ano / ne; podle toho verze whisperu a rychlost přepisu) |
| Odkud chodí záběry | _nevyplněno_ (chat, složka na disku, Google Disk…) |
| Kam se odevzdává hotové video | _nevyplněno_ (složka na počítači, Google Disk…) |
| Hudba | _nevyplněno_ (přidá člověk při nahrávání na síť / vkládá se do videa) |
| Styl titulků | výchozí z `config/styl.json`, vlastní změny v `<nástroje>\styl.json` |
| Slova a jména pro přepis | _nevyplněno_ (patří do `whisper_prompt` v `<nástroje>\styl.json`) |

**Když sekce chybí nebo v ní chybí složka nástrojů, začni receptem
`recepty/instalace.md`.** Ostatní položky doplň, až na ně poprvé přijde řeč:
zeptej se, nehádej.

**Vlastní styl člověka** (barvy, font, jazyk, slova pro přepis) patří do
`<nástroje>\styl.json`, jen klíče, které se mění; skripty ho položí přes výchozí
`config/styl.json` skillu. `config/styl.json` ve skillu neměň.

## Než začneš

1. `<nástroje>\venv\Scripts\python.exe <skill>\scripts\nastaveni.py` vypíše, jestli jsou
   nástroje na místě, a plné cesty k nim (ffmpeg nemusí být v PATH). Když venv
   ještě není, pusť ho přes `py` (potřebuje jen standardní knihovnu).
   Složku nástrojů máš v Nastavení; skripty ji berou z proměnné prostředí
   `VIDEO_NASTROJE`, jinak z `<pracovní složka>\nastroje` podle proměnné `CLAUDE_PRACE`.
   `VŠE PŘIPRAVENO` = jde všechno. `PRO SESTŘIH ZE ZÁBĚRŮ PŘIPRAVENO` = jde
   `sestrih-ze-zaberu`; whisper a modely doinstaluj, až když člověk chce reely
   s titulky, do té doby je nenabízej. `NĚCO CHYBÍ` → `recepty/instalace.md`
   (a nic nestahuj bez souhlasu člověka).
2. Na každé zdrojové video (každou hromadu záběrů) nová session. Dlouhá session
   prodražuje každý krok.
3. Přečti `reference/pasti.md`. Každá past v něm už jednou stála přestříhání.
4. Odkud vzít záběry: `reference/zdroje.md`.
5. Pracovní soubory patří do složky úkolu `<pracovní složka>\<úkol>\` s podsložkami
   `zdroj\`, `prace\`, `vystup\` (pracovní složka je v Nastavení). Nikdy do repa
   se skilly ani do synchronizované složky. Nikdy do složky, která patří jinému
   uživateli počítače, a nepoužívej ani nástroje, které v ní leží.

## Recepty

| Recept | Kdy |
|---|---|
| `recepty/instalace.md` | první použití, nový počítač, chybí nástroj |
| `recepty/sestrih-ze-zaberu.md` | záběry bez mluvení → reel se zrychlením, fotkami, předěly, přechody a hudbou (`reference/hudba.md`) |
| `recepty/reels-z-videa.md` | dlouhé mluvené video → dávka reelů (minutáž, výběr, střih, korektura titulků, třídění) |
| `recepty/upravy-reelu.md` | oprava titulku, posun střihu, verze bez háčku, přejmenování, zvýraznění slov |
| `recepty/styl-titulku.md` | ladění vzhledu titulků a háčku (font, barvy, velikost, umístění) |

Opakovaný formát jednoho člověka (co ukázat, v jakém pořadí, jak rychle, kam to
uložit) nepatří sem, ale do jeho vlastního skillu jako recept, který se na tyhle
recepty odkazuje.

## Skripty

| Skript | Co dělá |
|---|---|
| `nastaveni.py` | cesty k nástrojům, styl z `config/styl.json` a `<nástroje>\styl.json`; při načtení sníží prioritu procesu; spuštěný sám = kontrola instalace; `nastaveni.py <příkaz>` = příkaz s nižší prioritou (delší `<ffmpeg>` z receptů) |
| `strih.py` | sestřih podle `strih.json`: úseky různou rychlostí, fotky s přiblížením, přechody (prolnutí, stmívání), začátek z černé a konec do černé, otočení a zrcadlení, hudba dorovnaná na délku |
| `arch.py` | kontaktní arch snímků v zadaných časech (`1:46-2:12/1`) k prohlížení záběrů |
| `nahled.py` | mobilní náhled 720 × 1280 a kopie do složky k třídění, kontrola zvukových paketů (`--kontrola`) |
| `prepis.py` | zvuk 16 kHz + podrobná minutáž celého videa (`--jen-zvuk`, když minutáž už je) |
| `davka.py` | seznam klipů (časy + první/poslední slova) → spec.json s hranicemi dorovnanými do pauz |
| `build_vse.py` | postaví specy (použije `<name>_opravy.txt`), vypíše POZOR z buildu, zkontroluje zvuk; `--jen-titulky` = jen přepis k opravám |
| `reel.py` | `build spec.json` = jeden reel (vždy s přesnými časy titulků a kontrolou hranic); `text`/`words` = výpis přepisu whisperu |
| `casy.py` | přesné časy titulků podle zvuku reelu (build ho volá sám); ručně = úseky řeči vedle řádků titulků |
| `hranice.py` | hranice částí ověřené zvukem: pauza, hlasitost a ZCR, přepis úseku samotného (build ho volá sám) |
| `ctverec.py` | rozložení pro záznam na šířku pod 1080p: čtverec 1,5× uprostřed, rozmazané pozadí, oči na spojích |
| `tit.py` | titulky s čísly řádků; `--text soubor` = přepis reelu |
| `oprav.py` | opravy titulků podle čísel řádků (`N=text`, ze souboru kvůli uvozovkám) |
| `snap.py`, `najdi.py`, `kolem.py`, `slova.py`, `energie.py`, `segs.py` | hranice střihu: pauzy, slova kolem času, hlasitost a ZCR, ponechané úseky |

Přesný zápis vstupů (`strih.json`, `spec.json`, `davka.json`) je v hlavičce
příslušného skriptu. Než ho poprvé píšeš, hlavičku si přečti.

## Styl

`config/styl.json` (s vlastními změnami z `<nástroje>\styl.json`) platí pro **reely s titulky** (`reel.py` a spol.): vzhled
titulků a háčku, zkracování pauz, rozměr, kvalita a hlasitost výstupu. Font,
barvy, velikosti, umístění, jazyk řeči (`whisper_jazyk`, výchozí `cs`) i slova
pro přepis (`whisper_prompt`) se mění tam, ne ve skriptech.

**Sestřih ze záběrů (`strih.py`) styl nečte.** Výstup má pevně 1080 × 1920,
30 snímků/s a hudbu na −14 LUFS (konstanty na začátku `strih.py`); co jde měnit,
je ve `strih.json`. Jiný formát (4:5, na šířku) `strih.py` neumí: řekni to,
neslibuj ho.

 Jeden reel si může styl přepsat klíčem `"styl"` ve spec.json. Slova
trvale jinou barvou: `"zvyraznit": [...]` ve specu nebo `"z": true` u slova
v `titulky.json`. Podrobnosti v `recepty/styl-titulku.md`.

Skill **nepřibaluje žádné fonty ani hudbu**. Font se bere z těch, které jsou
v počítači nainstalované (výchozí Segoe UI Black je součást Windows). Vlastní
font si člověk obstará a nainstaluje sám a odpovídá za jeho licenci. Hudba viz
`reference/hudba.md`.

## Co je dobrý reel (výchozí kritéria)

Platí, dokud člověk neřekne jinak. Co si upraví, zapiš do Nastavení (sekce Video editor), opakovaný formát do
jeho vlastního skillu.

- **Divák se chytí v první 1–2 s.** To nejlepší patří na začátek.
- **Srozumitelný bez kontextu.** Odkaz na něco, co zaznělo dřív, čtení chatu nebo
  odpověď konkrétnímu člověku klip shazuje. Když to nejde odstřihnout, napiš to
  do poznámek.
- **Reklama nekončí beznadějí.** Chybí-li naděje nebo řešení, dohledej závěr jinde
  v záznamu (stejné oblečení a prostředí; jak slepit, viz `reels-z-videa`, krok 3).
- **Háček = dva řádky:** `["myšlenka", "pointa"]`, pointa větším písmem.
- **Nejlepší kusy ve dvou verzích:** s háčkem a `_bez_hooku` (hodí se, když háček
  dělá až popisek nebo text reklamy).
- **Osobní příběhy třetích lidí** (rozvod, nemoc, děti jménem) jen se souhlasem;
  bez něj vynechat a napsat proč.
- U sestřihu bez mluvení: co se má ukázat, běží normálně; hluchá místa se zrychlí.
  Ukázané momenty se kvůli délce nekrátí.

## Složky a předávání

- Jeden úkol = jedna složka `<pracovní složka>\<úkol>\`:
  `zdroj\` (stažené záběry), `prace\` (pracovní soubory, archy, cache úseků),
  `vystup\` (ostrá MP4). U reelů s titulky je ve `vystup\` navíc `titulky.json`,
  `prepisy\<name>.txt`, `POZNÁMKY.md` a pracovní soubory buildu (`.ass`, `.zvuk.*`,
  `.casy.txt`, `.hranice.txt`, `.spoje.json`, cache `_casy\`).
- Ke kontrole posílej **mobilní náhled** (`_mobil.mp4` z `nahled.py`), ne ostrou
  verzi: je malý a přehraje se i v telefonu. V appce ho pošli nástrojem pro
  odeslání souboru (`SendUserFile`), jinak řekni, kde leží.
- **Co už člověk roztřídil nebo schválil, se mu nemění pod rukama.** Do jeho složek
  jen na pokyn.
- Hotové video odevzdej tam, kam říká Nastavení. Nahrání na cloudový disk až na
  pokyn. Kudy nahrávat, řeší skill `nastroje`; když cesta velký soubor neunese,
  řekni to a nech nahrání na člověku (soubor mu ukaž v Průzkumníku).
- Po dokončení řekni, co po práci zůstalo na disku a kolik to zabírá, a zeptej
  se, co smazat. Sám hotové výstupy ani zdroje nemaž.

## Historie

- **v1.2** (2. 12. 2026) — skill přichází z marketplace Jumpstart by Bara: nastavení v `~/.claude/CLAUDE.md` (sekce Video editor), vlastní styl v `<nástroje>\styl.json`, který skripty pokládají přes výchozí `config/styl.json`.
  🔎 3 kola review (společně pro čtyři převzaté skilly), čisté třetí. Opravilo: pokyny k zápisu do souborů skillu (pasti, skript, zdroje, styl) přesměrované do CLAUDE.md člověka a jeho složky nástrojů.
- **v1.1** (28. 11. 2026) — pracovní složka a nástroje se berou z proměnné `CLAUDE_PRACE`, žádná pevná cesta.
- **v1.0** (28. 11. 2026) — první obecná verze pro Jumpstart. Vznikla zobecněním
  Bářina skillu `video-editor`: bez cest, lidí a stylu konkrétního projektu,
  s nastavitelným stylem titulků a jazykem přepisu.
