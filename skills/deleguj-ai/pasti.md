# Pasti

Co se ukázalo za běhu. První várka pochází ze zdrojového skillu (listopad
2026, Antigravity CLI na Windows). Nová past = nový řádek s datem (jen autorka skillu; past člověka patří do
jeho `CLAUDE.md`, sekce Deleguj AI).

## Gemini (Antigravity CLI)

- **Bez okna pouští příkazy, i když je nepovolíš.** Bez `deny command(*)`
  spustilo `echo` i `python -c`. Zákaz drží soubor s oprávněními, proto vždy
  přes `gemini.ps1`. Příkazy nepovoluj ani „jen čtecí“: každý příkaz obejde
  zákaz čtení citlivých míst, přes `>` nebo spojení příkazů i zákaz zápisu.
  Změnu oprávnění rozhoduje člověk.
- **Vymýšlí odkazy.** V testovací rešerši vedl 1 ze 3 odkazů na neexistující
  stránku. Odkazy vždy ověř.
- **Při dlouhém výstupu umí zopakovat celý blok textu.** Odpověď vypadá
  v pořádku, pozná se to jen kontrolou věrnosti nebo délky. Proto se sem
  nedávají úlohy „přepiš celý text“.
- **Bezpečnostní filtr Googlu** zablokuje pasáže s hrubými slovy nebo násilím,
  hlavně když má Gemini takový text samo psát; hledání ve stejném textu
  většinou projde. Gemini se pak snaží filtr obejít, i za cenu zkreslení textu
  (při testu si kvůli tomu psalo vlastní skripty). Proto do každého zadání
  s dlouhým textem: „Když tě zablokuje filtr, nic neobcházej a slova
  nenahrazuj; vrať, co máš, a napiš, který úsek neprošel.“ Zbytek dodělej sám.
- **Prázdná odpověď se `status: SUCCESS`** = něco se zamítlo nebo zablokovalo.
  `gemini.ps1` vypíše `VAROVANI:` s důvodem z chybového výstupu.
- **Zadání v příkazové řádce max. asi 30 000 znaků** (limit Windows). Dlouhý
  text přes soubor a „Přečti soubor …“.
- **České uvozovky „…“ rozbijí řetězec v PowerShellu** (PowerShell je bere
  jako `"`). Zadání proto do souboru a `-ZadaniSoubor`.
- **`--mode plan` nepoužívat:** agent místo práce plánuje a sahá po příkazech.
- **Limit tarifu se nedá zjistit dopředu.** Ukáže se, až dojde. Pak dělej
  práci sám a řekni to člověku.
- **Tečka v cíli pravidla oprávnění je zástupný znak.** Zákaz končící na `\.`
  zakázal celou nadřazenou složku.

## Codex

- V sandboxu `workspace-write` na Windows nezapíše do pracovní složky.
  Obrázky ber z `~/.codex/generated_images`, text z výstupu.
- Výstup na chybový kanál převádí PowerShell 5.1 na „NativeCommandError“,
  i když všechno proběhlo. Rozhoduje text odpovědi, ne červená hláška.
