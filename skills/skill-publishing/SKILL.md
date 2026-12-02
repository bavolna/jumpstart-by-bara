---
name: skill-publishing
description: "Vydávání vlastních skillů pro Claude appku: kontrola SKILL.md (aby ho appka přijala), porovnání s verzí, kterou má appka, nezávislé review v kolech do čistého kola, uložení verze do vlastního repa na GitHubu, zabalení do zipu a cesta do appky (zip nahraje člověk sám, nebo se skilly synchronizují z repa přes marketplace). Při prvním použití krok po kroku nastaví GitHub a repo. Použij VŽDY, když se vytváří nebo upravuje jakýkoli vlastní skill, a to před zabalením a uložením. Dál použij, když člověk řekne „ulož skill“, „naverzuj to“, „dej to na GitHub“, „zabal skill“, „chci zip skillu“, „nahraj skill za mě“, „nejde mi nahrát skill“, „proč to appka nebere“, „zkontroluj skill“, „nastav mi GitHub pro skilly“, „chci, ať se mi skilly aktualizují samy“, „přidej marketplace“, nebo když nahrání vrátí chybu typu „field 'description' in SKILL.md must be at most 1024 characters“."
---

# Vydávání vlastních skillů

Tenhle skill hlídá život vlastního skillu: kontrola, verze, GitHub, zip a cesta
do appky. Obsah skillu (co má dělat, jak má znít) pomáhá vymyslet `skill-creator`.
Tenhle skill ho pak **vydá**.

Níž se mluví o **člověku**: to je ten, pro koho pracuješ a jehož skilly vydáváš.

V appce najde člověk skilly pod **Plugins** v levém menu (ve starším rozhraní
**Customize → Skills** nebo **Customize → Plugins**). Je to totéž místo.

## Jak s člověkem mluvit

- **Krok po kroku.** Jeden krok, počkat na „hotovo“, další krok.
- **Obyčejná slova.** Ne „pushni na remote“, ale „uložím to na tvůj GitHub“.
- **Kde to jde, udělej to sám.** Po člověku chceš jen to, co za něj udělat nejde:
  přihlásit se, potvrdit, kliknout v nastavení appky.
- **Když má kliknout, řekni přesně kam.** Když nevíš, jak obrazovka vypadá, zeptej se,
  co vidí. Názvy tlačítek se v appce občas mění.
- **Když něco selže**, řekni to rovnou a lidsky a navrhni, co dál.
- **Hesla a tokeny nikdy do chatu ani do terminálu v appce.** Přihlášení probíhá
  v prohlížeči nebo v samostatném okně PowerShellu, které otevřeš přes `Start-Process`.
  Co člověk v tom okně píše, nečteš. Když ti token pošle do chatu, řekni mu, ať ho
  na GitHubu zruší a vygeneruje nový.

## Nastavení

Tenhle skill si člověk přidává z veřejného repa, takže do něj nic nezapisuj.
Nastavení člověka patří do jeho souboru `~/.claude/CLAUDE.md` (na Windows
`%USERPROFILE%\.claude\CLAUDE.md`), do sekce **„Moje skilly“**:

```markdown
## Moje skilly
- Oslovení: <jak člověka oslovovat>
- GitHub účet: <login>
- Repo se skilly: https://github.com/<login>/<jméno>-claude-skills (soukromé)
- Složka s repem na tomhle počítači: <celá cesta>
- Do appky: zip / marketplace
```

**Když tahle sekce chybí nebo v ní chybí GitHub či složka s repem, začni prvním
nastavením** (`reference/prvni-nastaveni.md`) a teprve pak dělej, oč člověk žádá.
Na jiném počítači může být složka jinde: když cesta neexistuje, zeptej se.

## 0. Kde běžíš

| Prostředí | Jak poznat | Co jde |
|---|---|---|
| **Claude appka na počítači** (záložka Code) | máš terminál a disk | všechno |
| **Cowork / cloud / chat v prohlížeči** | linuxový sandbox nebo žádné soubory | úprava a kontrola hlavičky; **review, uložení na GitHub ani zip ne** (review potřebuje pomocníka, viz sekce 5) |
| **mobil** | člověk píše z telefonu | nic nevydáš; připrav změnu a řekni, že dokončení čeká na počítač |

⛔ **Verze nahraná do appky bez uložení na GitHub se při příští úpravě tiše přepíše
starší verzí z GitHubu.** Proto vždy nejdřív GitHub, potom appka.

## 1. Porovnání s appkou (před každou úpravou)

**Než sáhneš na soubor skillu, ověř, že appka nemá novější verzi než repo.**
Jinak svou úpravou přepíšeš verzi, kterou někdo nahrál zipem a neuložil na GitHub.

1. Ve složce s repem `git pull`. Needituj podle toho, co máš v paměti z dřívějška.
2. Zjisti, co má appka. Skilly nahrané v appce leží i na disku a obvykle je najdeš:
   ```bash
   ls -dt "$LOCALAPPDATA"/Claude*/claude_*/rpm/*/*/plugin_*/skills/<název> \
          "$APPDATA"/Claude*/claude_*/rpm/*/*/plugin_*/skills/<název> \
          "$HOME"/.claude/skills/<název> 2>/dev/null | head -1
   ```
   Umístění se liší podle instalace a verze appky. Když nic nenajdeš, cestu
   nehádej: požádej člověka, ať v appce otevře kartu skillu (Customize → Skills
   nebo Plugins), záložku s obsahem, a řekne ti verzi z první položky `## Historie`.
3. Když jsi složku našel, porovnej celou složku, ne jen `SKILL.md`:
   `diff -r --strip-trailing-cr "<složka z appky>" "<repo>/skills/<název>"`.
   Rozdíl jen v zápisu hlavičky (appka slije `description` do jednoho řádku)
   se nepočítá.

| Stav | Co udělat |
|---|---|
| appka = repo | edituj |
| appka má **starší** verzi | edituj a připomeň člověku, že novou verzi ještě nenahrál |
| appka má **něco navíc** | **needituj.** Nejdřív obsah z appky ulož do repa, jinak ho přepíšeš |
| skill v appce není | autorita je repo; edituj a řekni člověku, že skill v appce chybí |

Skilly, které chodí do appky přes marketplace (sekce 4), mají zdroj jen v repu,
u nich stačí krok 1.

## 2. Kontrola SKILL.md (povinná před každým zipem a uložením)

Appka skill s vadnou hlavičkou odmítne až při nahrání a marketplace ho tiše
nenačte. Proto se kontroluje dřív, skriptem, ne od oka:

```bash
node    "<cesta k tomuhle skillu>/scripts/validate_skill.js" "<složka skillu>"   # počítač (Windows)
python3 "<cesta k tomuhle skillu>/scripts/validate_skill.py" "<složka skillu>"   # Cowork, Mac, Linux
```

Cestu k tomuhle skillu znáš z umístění tohohle `SKILL.md`. Když ji nemáš, stáhni
si skripty z veřejného repa `https://github.com/bavolna/jumpstart-by-bara`
(složka `skills/skill-publishing/scripts/`) do pracovní složky mimo repo člověka.

Na Windows obvykle není Python, proto se tam kontroluje přes `node`.
**Chybějící Python ani node není důvod kontrolu přeskočit.** Když neběží ani jedno,
řekni to a nevydávej ruční čtení za kontrolu.

Výsledek: `✓` v pořádku · `!` blíží se limitu · `✗` appka to odmítne.
**Exit 1 = nebalit, neukládat**, opravit a zkontrolovat znovu. Nula nalezených
skillů je taky chyba: dal jsi skriptu špatnou cestu.

### Pravidla hlavičky (frontmatteru)

| Pole | Pravidlo |
|---|---|
| `description` | max **1024 znaků**, žádné `<` ani `>` |
| `name` | malá písmena, číslice a pomlčky, max 64 znaků, ne `--`, ne pomlčka na kraji |
| `compatibility` | max 500 znaků |
| povolená pole | jen `name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility` |
| `SKILL.md` | právě jeden ve složce skillu |

Když `description` přeteče, zkracuj nejdřív popis toho, jak skill funguje (patří
do těla SKILL.md), a **spouštěcí fráze až naposled**: podle nich se skill spustí.

**Pojmenování:** název skillu = název složky v repu. Malá písmena, bez diakritiky,
slova spojená pomlčkou.

## 3. Verze

Verze je v **první položce sekce `## Historie`** na konci SKILL.md, např.
`- **v1.2** (10. 11. 2026) — co se změnilo`. Každá změna skillu = nová položka
a vyšší číslo (malá změna `v1.2` → `v1.3`, velký přepis `v1.x` → `v2.0`).
Když skill Historii nemá, založ ji jako `v1.0`. Změna bez nové verze je chyba:
buď se nic nezměnilo, nebo se zapomnělo na Historii.

## 4. Jak se skill dostane do appky

Claude skill do appky **nenahraje**: k nastavení appky ani claude.ai nemá přístup
a nic se neobchází (jiný prohlížeč, ovládání počítače). Když člověk řekne „nahraj
to za mě“, vysvětli to jednou větou a nabídni jednu ze dvou cest. Kterou člověk
používá, je v Nastavení (řádek „Do appky“).

### Cesta A: zip, nahraje člověk

Zip se jmenuje `<název>-v<verze>.zip`, uvnitř je **jedna složka pojmenovaná přesně
jako skill** (bez verze) a v ní `SKILL.md`. Cesty v zipu musí mít dopředná
lomítka, jinak appka hlásí „Zip file contains path with invalid characters“.
Balí se ze složky s repem, až po uložení na GitHub. Na Windows:

```powershell
powershell -ExecutionPolicy Bypass -File "<cesta k tomuhle skillu>\scripts\zabal_skill.ps1" -Repo "<složka s repem>" -Nazev "<název>" -Verze "<verze>"
```

Skript zip uloží do Stažených souborů, sám ho zkontroluje a otevře Průzkumníka s vybraným souborem. Mimo Windows
zabal `zip -r` ze složky `skills/` a zkontroluj, že kořen zipu je jedna složka.

Proveď člověka nahráním:

1. „Otevři v Claude appce **Plugins** (nebo **Customize → Skills**).“
2. „Klikni na **+** nebo **Add** a vyber nahrání souboru (**Upload**).“
3. „Vyber soubor `<název>-v<verze>.zip`.“ (Průzkumník už je otevřený.)
4. U skillu, který v appce už je, se appka zeptá, jestli ho nahradit. „Potvrď nahrazení.“
5. „Napiš mi, až to bude nahrané.“

Novou verzi uvidí až **nová** konverzace. Po potvrzení nahrání zip smaž (jen ten
svůj, podle názvu); zdrojem je GitHub.

### Cesta B: marketplace, skilly z repa

Repo člověka se jednou přidá do appky jako **marketplace**. Pak se každá verze
uložená na GitHub dostane do appky bez zipu. Postup (soubor
`.claude-plugin/marketplace.json` v repu a přidání v appce) je
v `reference/marketplace.md`. Po uložení nové verze řekni člověku, jak ji dostane
(`reference/marketplace.md`, „Nová verze“): web se zapnutým Sync automatically
by ji měl stáhnout sám, v desktopové appce klikne u marketplace **Check for updates**.

Skill ze soukromého repa se ukáže jen tomu, kdo k repu má přístup.

## 5. Postup při každé změně skillu

1. **Porovnání s appkou** (sekce 1).
2. Uprav skill ve **složce s repem** (`skills/<název>/`), nástroji Write/Edit
   (kvůli diakritice ne přes `echo`).
3. Přidej položku do `## Historie` (sekce 3).
4. **Kontrola** (sekce 2). Neprošla → oprav a znovu.
5. **Nezávislé review** (níž), sám, bez vyzvání, u každé změny.
   **Bez čistého kola se na GitHub neukládá.**
6. **Ulož na GitHub jen složku tohoto skillu.** V repu může zároveň pracovat jiná
   session. Nikdy `git add -A` ani `git add .`:
   1. `git status --short` a podívej se, co je změněné.
   2. `git add -- skills/<název>/` (u marketplace i `.claude-plugin/marketplace.json`,
      když jsi ho měnil).
   3. `git commit -m "…" -- skills/<název>/` (a případné další cesty z bodu 2).
      Zpráva česky: `feat: nový skill X`, `fix: úprava Y ve skillu Z`.
   4. `git show --stat HEAD`: v commitu smí být jen to, co jsi přidal. Pak `git push`.
   5. `git status --short`: ve složce tvého skillu nesmí nic zůstat. Cizí změny
      nech být a řekni člověku, že v repu leží rozpracovaná práce jiné session.

   Člověku to hlas jako „uložil jsem verzi X na tvůj GitHub“.
7. **Do appky** (sekce 4): zip a provést nahráním, nebo u marketplace jen říct,
   jak novou verzi dostane (sekce 4, cesta B).
8. Když si člověk vede dokumentaci skillů (Notion, dokument), zapiš do ní verzi
   a co se změnilo **až po uložení na GitHub**.

Když `git push` neprojde, nic z kroků 7 a 8 nevydávej za hotové. Řekni člověku,
že verze je zatím jen u něj na počítači, a co s tím uděláš (sekce 6).

### Nezávislé review

**Kdy:** u **každé** úpravy skillu, i u malé. Rozsah podle velikosti změny:
u překlepu stačí krátké kolo nad rozdílem, u nového skillu nebo přepisu postupu
projde recenzent celý skill.

**Před prvním kolem.** Když změna ruší nebo mění fakt, najdi jeho staré znění
v celém repu (`git grep`) a zbytky oprav rovnou.

**Kolo za kolem, dokud nedoběhne čistě.** Po každém kole oprav blokující nálezy,
pusť kontrolu (sekce 2) a **další kolo s novým pomocníkem**. **Čisté je kolo, které
nevrátí žádný blokující nález.** Kolo s opravenými nálezy čisté není: opravy musí
vidět další recenzent. Nález, který zamítneš s důvodem (nesedí fakticky), kolo
neshazuje; důvod napiš člověku. Když se nález točí v kruhu, rozhodni podle testu
dopadu a dalším kolům ho předej jako „známé, neotvírat“.

**Test dopadu.** U každého nálezu recenzent odpoví na tři otázky:

1. Co by Claude udělal jinak? U dvojího výkladu uvede oba. Když postup vyjde stejně,
   nehlásí to.
2. Bude pak výsledek špatně, nebo je to jen zbytečná práce navíc?
3. Všimne si toho někdo včas?

**Blokující** je nález, po kterém je výsledek špatně a včas si toho nikdo nevšimne,
nebo který by vedl ke škodě na penězích, chybnému zápisu do ostrého systému, úniku
hesla či klíče nebo ztrátě dat. Ostatní skutečné nálezy jsou **odložené**: kolo
neshazují, vyjmenuješ je člověku. Styl a slovosled recenzent nehlásí.

**Od druhého kola** dostane recenzent jen to, co se od minulého kola změnilo:
před opravami si ulož kopii složky skillu do dočasné složky mimo repo (`$env:TEMP`) a do zadání
dej rozdíl proti ní (`git diff --no-index <kopie> <složka>`; návratový kód 1
znamená jen „jsou rozdíly“). Celý skill znovu jen tehdy, když oprava změnila logiku.

**Proti bobtnání.** Oprava má být co nejmenší: radši přepsat nebo zkrátit
existující větu než přidat odstavec, radši škrtnout než vysvětlovat.

**Kdo a s čím.** Recenzi dělá pomocník (nástroj Agent), který nezná průběh
konverzace, v každém kole nový. Pomocník nic neupravuje, jen vrací nálezy. Dostane:

- cestu ke složce skillu a rozdíl změny jen téhle složky (`git diff -- skills/<název>/`;
  nové soubory vyjmenuj), u nového skillu celou složku;
- k čemu skill slouží a z čeho vznikl;
- test dopadu a definici blokujícího nálezu;
- seznam „známé, neotvírat“: zamítnuté nálezy a rozhodnutí člověka;
- na co se zaměřit: věcné chyby; rozpory uvnitř skillu a s ostatními skilly člověka;
  místa, která jde vyložit dvojím způsobem; cesty, skripty a odkazy, které
  neexistují; příkazy, které by udělaly něco jiného, než text slibuje; zbytečný
  přírůstek textu.

**Po čistém kole** doplň do položky v `## Historie` řádek
`🔎 <počet> kol review, čisté <kolikáté>. Opravilo: <stručně co>.` Člověku to shrň
jednou větou a vyjmenuj odložené věci.

Když nástroj Agent nemáš (chat v prohlížeči, mobil), review neuděláš. Na GitHub
pak nic neukládej: dej člověku upravený skill jako soubor a řekni, že review
a vydání čekají na appku na počítači.

## 6. Když něco nejde

| Co se stalo | Co s tím |
|---|---|
| `git` nebo `node` není nainstalovaný | `reference/prvni-nastaveni.md`, krok 1 |
| `git push` hlásí přihlášení / 401 / 403 | GitHub člověka odhlásil. Otevři mu samostatné okno PowerShellu a proveď ho přihlášením (`reference/prvni-nastaveni.md`, krok 2) |
| `rejected … non-fast-forward` | na GitHubu je novější verze. `git pull --no-rebase --no-edit` a pak `git push`. **Nikdy `--force` ani `git stash`.** Konflikt neřeš sám, ukaž ho člověku obyčejnými slovy |
| v odeslaném commitu je cizí skill | historii nepřepisuj (žádný `--force`, `reset` ani `rebase`). Řekni člověku, který commit to je |
| appka odmítne zip | přesné znění chyby → sekce 2 nebo 4 |
| skill z marketplace se v appce neukázal | `reference/marketplace.md`, „Když se skill neukáže“ |

## 7. Skilly z Jumpstart by Bara

Skilly z veřejného repa Jumpstart by Bara (i tenhle) si člověk přidává jako
marketplace a nové verze dostává z repa (`reference/marketplace.md`). **Nekopíruj je do
repa člověka** a neupravuj je: změna by se při příští aktualizaci ztratila.
Když člověk chce skill jinak, udělej z něj jeho vlastní skill **s jiným názvem**
a vydej ho podle sekce 5. Chybu nebo nápad k jumpstartovému skillu řekni člověku,
ať dá vědět autorce (Issues v repu `bavolna/jumpstart-by-bara` na GitHubu).

## Na co si dát pozor

- **Chyba přijde z appky, ne z gitu.** Commit projde i s vadnou hlavičkou,
  proto je kontrola vlastní krok.
- **Description není dokumentace.** Je to věta pro Clauda, kdy skill spustit.
  Vysvětlování patří do těla SKILL.md, kde limit není.
- **Nahrávat vždy celý zip**, ne jen `SKILL.md`, když má skill další soubory.

## Historie

- **v2.1** (2. 12. 2026) — první nastavení zakládá repo se skilly v datové složce
  Clauda (`CLAUDE_DATA`), ne v Dokumentech. 🔎 2 kola review (spolu se složkou
  `nastaveni/`), čisté druhé. Opravilo: zákaz klikat v nastavení claude.ai jako
  pravidlo, ne jako fakt.
- **v2.0** (2. 12. 2026) — veřejná verze pro Jumpstart by Bara: nastavení
  v `~/.claude/CLAUDE.md` místo v kopii skillu, porovnání s appkou před úpravou,
  do appky buď zip (nahraje člověk), nebo marketplace z repa, Notion jen volitelně.
  🔎 3 kola review, čisté třetí. Opravilo: slib automatické aktualizace (desktop
  jen přes Check for updates), zip a kopie pro review mimo repo, kontrola
  soukromého repa, kontakt přes Issues.
