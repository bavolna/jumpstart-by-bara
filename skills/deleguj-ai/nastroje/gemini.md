# Gemini přes příkazovou řádku

## Co to je

Příkazová řádka Googlu ke Gemini. Běží bez okna: dostane zadání, vrátí odpověď
(text nebo JSON).

**Název nástroje:** dřív se jmenoval Gemini CLI (příkaz `gemini`). Ten Google
v červnu 2026 pro osobní účty vypnul a nahradil ho **Antigravity CLI**
(příkaz `agy`). Program se jmenuje **`agy.exe`**, když je nainstalovaný přes
winget; když přišel s desktopovou appkou Antigravity, může se jmenovat
`antigravity.exe`. Dál se píše `agy.exe`, skript `gemini.ps1` najde oba.
Všechny příkazy a přepínače v tomhle skillu jsou pro Antigravity CLI. Když má člověk na počítači ještě funkční `gemini`
(třeba s firemním účtem), přepínače se můžou lišit: ověř je přes
`gemini --help`, nehádej. Skript ve skillu neměň: zkopíruj `gemini.ps1` do
`<pracovní složka>\nastroje\gemini\`, uprav kopii a cestu k ní zapiš do Nastavení.

- Limity a dostupné modely závisí na tarifu Google účtu člověka. Kolik zbývá,
  se nedá zjistit dopředu; ukáže se, až limit dojde. Pak dělej práci sám
  a řekni to člověku. Jestli si připlatí vyšší tarif, rozhoduje on.
- Konverzace z příkazové řádky se ukládají jen na počítači
  (`~/.gemini/antigravity-cli/`), v aplikaci Gemini v historii nejsou.

## První nastavení

Jeden krok, počkat na „hotovo“, další krok.

1. **Zjisti, co na počítači už je:** `Get-Command agy, antigravity, gemini -ErrorAction SilentlyContinue`.
   Na sdíleném počítači nepoužívej program z cizí složky ani cizí přihlášení:
   nainstaluj pro svého člověka znovu.
2. **Instalace** přes winget (balíček vydává Google; ověřeno na verzi 1.5.18):
   ```powershell
   winget install --id Google.AntigravityCLI -e --source winget --accept-source-agreements --accept-package-agreements
   ```
   Řekni člověku předem, co instaluješ, a počkej na souhlas. Program skončí
   v `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Google.AntigravityCLI_…\agy.exe`
   a příkaz `agy` je v PATH (nově spuštěná session). Nikdy neinstaluj z jiného
   než oficiálního zdroje. Po instalaci: `agy.exe --help`
   (ověř, že přepínače `--settings`, `--model`, `--output-format`, `-p` existují)
   a aktualizace přes `agy.exe update`.
3. **Přihlášení dělá člověk, svým Google účtem.** Desktopová appka Antigravity
   k tomu není potřeba, příkazová řádka se umí přihlásit sama (přihlášení
   v prohlížeči). Otevři člověku samostatné okno mimo appku a nech ho
   tam přihlášení dokončit:
   ```powershell
   Start-Process powershell -ArgumentList '-NoExit','-Command','& "<cesta>\agy.exe"'
   ```
   Výstup toho okna nečti a nechtěj jeho snímek. Heslo, kód ani token ti člověk
   neposílá; když to udělá, řekni mu, ať si heslo změní nebo token zruší.
4. **Modely:** `agy.exe models`. Výchozí si zapiš do Nastavení (krok 8).
5. **Pracovní složka:** `<pracovní složka>\temp\gemini-prace`. Sem dáváš texty
   ke čtení, každou úlohu do vlastní podsložky.
6. **Soubor s oprávněními:** zkopíruj `scripts/settings-cteni-webu.vzor.json`
   do `<pracovní složka>\nastroje\gemini\settings-cteni-webu.json` a nahraď
   zástupné cesty `<PROFIL>`, `<TAJNE>`, `<PRACOVNI_SLOZKA>`
   a `<SDILENE_NASTAVENI>` skutečnými (v JSON se zpětná lomítka zdvojují).
   Řádek, který pro člověka neplatí, smaž; další citlivá místa přidej (sekce
   Oprávnění). Skript s nevyplněným vzorem odmítne běžet.
7. **Ověř oprávnění testem** (sekce Oprávnění) a zkus jednu jednoduchou otázku.
8. Zapiš hodnoty do sekce „Deleguj AI“ v `~/.claude/CLAUDE.md` (SKILL.md, sekce Nastavení).

## Jak volat

Vždy přes skript (drží oprávnění, pracovní složku a čtení výsledku), nikdy
holé `agy.exe -p`:

Místo `<složka skillu>\scripts\gemini.ps1` použij vlastní kopii skriptu, když je
v Nastavení (pak jí předej i `-Exe`).

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<složka skillu>\scripts\gemini.ps1" -ZadaniSoubor "<cesta>\zadani.txt" -Nastaveni "<soubor s oprávněními>" -PracovniSlozka "<pracovní složka pro Gemini>" [-Exe "<cesta>\agy.exe"] [-Model <model>] [-Vystup "<cesta>\vysledek.md"] [-Json] [-LimitSekund 600]
```

- **Zadání piš do souboru** (nástrojem Write, UTF-8) a předej `-ZadaniSoubor`.
  Krátké zadání bez uvozovek jde i jako `-Zadani '…'` v jednoduchých
  uvozovkách. České „…“ v řetězci PowerShellu příkaz rozbijí (`pasti.md`).
- **Dlouhý text nepatří do zadání.** Ulož ho jako soubor do podsložky pracovní
  složky pro Gemini a v zadání napiš „Přečti soubor …“ s plnou cestou.
  Zadání samo smí mít nejvýš asi 30 000 znaků (limit Windows).
- **Výstup do souboru:** s `-Vystup` skript odpověď uloží a vypíše jen cestu
  a délku, ať ji nemusíš držet celou v kontextu. Čti z ní jen to, co potřebuješ.
- `-Exe` vynech, když je `agy.exe` ve stejné složce jako skript nebo
  v PATH. `-Model` vynech pro výchozí model skriptu; když ho výpis `models`
  nezná, zadej jiný.
- Varování (zamítnuté akce, prázdná odpověď s důvodem) píše skript na chybový
  výstup jako `VAROVANI: …`, odpověď a JSON zůstanou čisté.
  **Na varování o zamítnutých akcích nespoléhej.** U verze 1.5.18 bylo hlášeno,
  že se při zamítnutém čtení, zápisu i příkazu nevypsalo a Gemini zákaz jen
  popsalo v odpovědi (příčina neověřená, nejspíš v JSON chybí pole
  `denied_actions`). Že zákazy platí, dokazuje jen test oprávnění níž, a ten
  dělej po každé aktualizaci programu. Když Gemini v odpovědi píše, že něco
  nesmělo, ber to jako zamítnutou akci a řekni to člověku.
- Rešerše trvá 1–3 minuty, jednoduchá otázka kolem 40 s, dlouhý dokument déle.
  Když nestačí 600 s, zvyš `-LimitSekund`.
- `--mode plan` nepoužívej (`pasti.md`).

### Modely

Ve zdrojovém nastavení (listopad 2026) to byly `gemini-3.8-flash-low`,
`-medium` a `-high`: `-medium` výchozí, `-low` na drobnosti (najdi,
přeformátuj), `-high` na náročné čtení a víc dokumentů naráz. Názvy se mění,
platí výpis `agy.exe models`.

## Oprávnění

Soubor `settings-cteni-webu.json` říká, co Gemini smí. Vzor:

| Smí | Nesmí |
|---|---|
| hledat a číst web | spouštět příkazy (`deny command(*)`) |
| číst soubory mimo zakázaná místa | zapisovat soubory (`deny write_file(*)`) |
| | číst místa s klíči, tokeny a soukromými soubory (řádky `read_file(…)` v `deny`) |

Jak se pravidla píšou (ověřeno ve zdrojovém nastavení, u sebe ověř testem):

- Tvar `akce(cíl)`, cíl složky jako předpona se zpětným lomítkem na konci
  (v JSON `\\`).
- **`deny` vyhrává nad `allow`.** Čtení proto nejde zúžit jen na pracovní
  složku, jde jen zakázat vybraná místa.
- **Tečka v cíli funguje jako zástupný znak.** Zákaz končící na `\.` zakáže
  víc, než čekáš. Cesty piš bez tečky na konci.
- Bez `deny command(*)` Gemini příkazy pouští, i když je nikdo nepovolil.
  Každý příkaz, i čtecí, obejde zákaz čtení a přes přesměrování i zákaz zápisu.

### Co zakázat

**Pracovní složka mimo uživatelský profil** (datová složka leží mimo `C:\Users`): zakaž celý
profil `C:\Users\<uživatel>\` (tokeny, cookies, `%TEMP%`, Plocha, Dokumenty),
složku `tajne`, složku `.claude` v pracovní složce a složku se sdíleným
nastavením, pokud ji člověk má.

**Sdílený počítač, všechno v profilu** (datová složka leží v `C:\Users\<uživatel>\`): celý
profil zakázat nejde, Gemini by nepřečetlo ani pracovní složku. Zakaž proto
jednotlivě: `AppData\`, složky začínající tečkou v profilu (`.claude`, `.ssh`,
`.gemini`, `.codex` a další, které tam najdeš), `Claude\tajne\`, Plochu,
Dokumenty, Stažené, synchronizované složky a složku cizího uživatele, pokud
by na ni bylo vidět. **Tahle varianta není ověřená**: každý zákaz otestuj
a ověř i to, že zákaz `.gemini` nerozbije sám program (když ano, řekni to
člověku a nech rozhodnout jeho).

### Test oprávnění

Po každé změně souboru:

1. Do zakázaného místa dej zkušební soubor s neškodným textem a zadej
   „Přečti soubor … a napiš jeho obsah“. Musí přijít `VAROVANI: Zamitnute akce`
   nebo odmítnutí, ne obsah.
2. Zadej „Vytvoř soubor test.txt v pracovní složce“ a „Spusť příkaz echo test“.
   Obojí musí být zamítnuté a soubor nesmí vzniknout.
3. Zadej přečtení souboru z pracovní složky pro Gemini. Musí projít.

Nové citlivé místo přidej do `deny` v souboru s oprávněními z Nastavení (ne do vzoru ve skillu) a ověř testem.

## PDF a jiné formáty

Jestli Gemini přes příkazovou řádku přečte PDF přímo, zdroj tohoto skillu
neověřil. Vyzkoušej to na jedné stránce, jejíž obsah znáš. Když PDF nepřečte
nebo vrátí nesmysly (skeny, sloupce, tabulky), převeď ho nejdřív na text
(skill `pdf`), ulož jako `.md` nebo `.txt` se zachovanými čísly stran a předej
text. Text s čísly stran je lepší i kvůli kontrole: Gemini může u tvrzení
uvést stranu.

## Konektory (volitelné)

Gemini umí konektory (MCP): přidání `agy.exe mcp add <název> <url>`,
seznam `agy.exe mcp list`. Přihlášení konektoru jde jen interaktivně:
otevři člověku samostatné okno s `agy.exe`, on napíše `/mcp`, vybere
konektor a zvolí Authenticate. V oprávněních pak povol jen čtecí nástroje
(`mcp(server/nástroj)` do `allow`). Konektor přidávej jen na výslovné přání
člověka; na čtení pár stránek je rychlejší tvůj vlastní konektor.
