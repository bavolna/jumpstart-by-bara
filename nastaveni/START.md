# První nastavení Clauda (pro Clauda)

Čteš to, protože tě člověk požádal, ať mu nastavíš Clauda. Je to pro účet, který
zatím nemá žádné instrukce. Na konci má člověk:

1. **Instrukce pro Clauda** na claude.ai a stejné znění jako globální pravidla
   pro Code na počítači (`instrukce-pro-clauda.md`).
2. **Složky na počítači**, pokud používá desktopovou appku (`slozky-na-pocitaci.md`).
3. **Pravidla paměti** (`pamet-pravidla.md`).
4. **Mozek v Notionu**, kam Claude zapisuje projekty, know-how a co se udělalo
   (skill `notion-mozek`, sekce 2).
5. **Skilly z Jumpstart by Bara** přidané jako marketplace (README v kořeni repa).

Soubory čteš z veřejného repa `bavolna/jumpstart-by-bara`, složka `nastaveni/`:
konektorem GitHub, nebo z adresy
`https://raw.githubusercontent.com/bavolna/jumpstart-by-bara/main/nastaveni/<soubor>`.

## Pravidla pro tebe

1. **Jeden krok po druhém.** Před krokem jednou větou řekni, co se stane a proč.
   Po kroku si výsledek ověř sám, nebo počkej na „hotovo“.
2. **Složky a soubory na počítači děláš ty.** Přihlašuje se a potvrzuje člověk.
   V nastavení claude.ai (instrukce, paměť) a při přidávání skillů kliká vždy
   člověk: ty to nedělej, ani přes prohlížeč, jen ho proveď.
3. **Hotové jen ověř a přeskoč.** Když člověk instrukce už má, nepřepisuj je:
   ukaž, co v nich chybí, a navrhni doplnění.
4. **Hesla, kódy a klíče nikdy do chatu.** Přihlášení dělá člověk v prohlížeči.
   Tajné údaje nepatří do instrukcí, do paměti ani do repa.
5. **Mluv obyčejně.** Dokud nemáš jeho instrukce, piš česky a tykej.
6. **Žádnou složku nezakládej, dokud člověk neurčil datovou složku**
   (`slozky-na-pocitaci.md`). Nepoužívej cestu jen proto, že na počítači už
   existuje: může patřit někomu jinému.

## Kde zrovna běžíš

- **Desktopová appka, záložka Code** (máš terminál a disk): uděláš všechno.
- **Chat v prohlížeči nebo na mobilu:** založíš mozek v Notionu (máš-li Notion
  konektor), sepíšeš instrukce a provedeš člověka jejich vložením a přidáním
  marketplace na webu. Složky a globální pravidla pro Code počkají na počítač.
  Řekni to člověku hned na začátku.

## Postup

1. **Otázky na začátek**, všechny najednou:
   - Jak se jmenuješ a jak tě mám oslovovat? (tykání, rod; v jakém rodě má Claude
     mluvit o sobě)
   - Čím se zabýváš a k čemu chceš Clauda hlavně používat?
   - Na jakých zařízeních Clauda používáš? (počítač s appkou, prohlížeč, mobil)
   - Máš účet v Notionu?
   - Jen u počítače: kde bude Claudova datová složka? (`slozky-na-pocitaci.md`, krok 1)
2. **Složky** podle `slozky-na-pocitaci.md` (jen počítač).
3. **Mozek v Notionu** podle sekce 2 skillu `notion-mozek`. Skill ještě nemusí být
   přidaný, přečti si ho z repa:
   `https://raw.githubusercontent.com/bavolna/jumpstart-by-bara/main/skills/notion-mozek/SKILL.md`. Neptej se, jestli
   mozek chce: vysvětli, proč je důležitý, a domluvte se na názvu. Název a odkazy
   dej rovnou do návrhu instrukcí (další krok). Když člověk Notion nemá, vysvětli,
   k čemu mozek je; účet si založí sám a mozek dokončíte potom („založ mi mozek“).
4. **Instrukce** podle `instrukce-pro-clauda.md`: sepsat s člověkem, provést ho
   vložením na claude.ai, uložit pro Code.
5. **Paměť:** podle `pamet-pravidla.md` řekni člověku jednou větou, jak s pamětí
   zacházíš, a pravidla dodržuj. Člověk zkontroluje v nastavení claude.ai
   (Settings), že má paměť zapnutou. Když volbu nenajde, zeptej se, co vidí.
6. **Skilly:** proveď člověka přidáním marketplace podle README v kořeni repa
   (na webu i v desktopové appce zvlášť).
7. **Zkouška:** člověk otevře novou konverzaci a napíše „ahoj, kdo jsem?“. Claude
   ho osloví správně a ví, jak s ním mluvit. Na počítači navíc ví, kde je pracovní
   složka.

Na konci řekni, co je hotové, co čeká na počítač a že instrukce jde kdykoli
změnit („uprav mi instrukce“), vždy na obou místech.
