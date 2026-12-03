---
name: nastroje
description: "Kudy se Claude dostane na aplikaci nebo web, se kterým člověk pracuje: výběr cesty (konektor v appce, Composio, Make API bridge, přímé volání API z počítače, prohlížeč), napojení nového nástroje krok za krokem, hlídání operací na Make zdarma, bezpečné zacházení s klíči a zápis nástroje do Notionu. Použij, když člověk řekne „napoj mi X“, „chci, abys uměl sáhnout do X“, „připoj X“, „jde to přes Composio?“, „udělej na to bridge“, „propoj to přes Make“, „má X API?“, „kudy se dostaneš do X“, „nefunguje napojení na X“, „kolik mi zbývá operací v Make“, nebo když práce potřebuje data z nástroje, který ještě napojený není. Použij taky, když si nejsi jistý, kterou cestou na už napojený nástroj jít."
---

# Nástroje: kudy na který

Tenhle skill rozhoduje, **kudy** se dostaneš na aplikaci nebo web, a provede
napojením nového nástroje. Co se s daty pak dělá, řeší jiné skilly.

Než cokoli napojuješ, podívej se do **dokumentace nástrojů** v mozku člověka
(databáze v Notionu; název a odkaz má v instrukcích, oddíl „Notion = mozek“, viz
skill `notion-mozek`), jestli nástroj už kartu nemá. Když má, jdi cestou, která je na ní.
Když člověk mozek ještě nemá, tenhle krok přeskoč (mozek se založí až po napojení, sekce 7).

## 1. Pořadí cest

Zkoušej shora dolů a vezmi první, která stačí.

| # | Cesta | Kdy | Odkud funguje |
|---|---|---|---|
| 1 | **Konektor v appce** | služba ho má (Settings → Connectors): Google Disk, Gmail, Kalendář, Notion, GitHub a další | počítač, cloud, mobil |
| 2 | **Composio** | konektor není, nástroj je v Composiu | počítač, cloud, mobil |
| 3 | **Make API bridge** | není v Composiu, ale má API | počítač, cloud, mobil |
| 4 | **Přímé volání API z počítače** | má API a Make by nestačil operacemi | jen session na počítači |
| 5 | **Prohlížeč (Claude in Chrome)** | nemá API, nebo jde o pár kliknutí | jen počítač s Chromem |

Pro jeden nástroj můžou platit dvě cesty zároveň: z počítače přímo (4), z cloudu
přes bridge (3). Na kartě nástroje pak musí být obě a kdy kterou použít.

Kde běžíš, poznáš takhle: máš PowerShell a disk `C:\` → počítač. Jinak cloud nebo
mobil a cesty 4 a 5 nemáš.

## 2. Napojení nového nástroje

1. **Zjisti, co člověk potřebuje:** co má Claude v nástroji číst, co zapisovat
   a jak často. Od toho se odvíjí cesta i to, jestli stačí přístup jen ke čtení.
2. **Najdi cestu** podle sekce 1. U Composia hledej nástroj jeho vyhledáváním.
   Když tam není, ověř v dokumentaci nástroje, jestli má API a jak se k němu
   přihlašuje. Netvrď, že API má nebo nemá, dokud jsi to nenašel.
3. **Řekni člověku návrh jednou větou** (kudy, co to umožní, co to stojí) a počkej
   na souhlas.
4. **Napoj** podle sekce 3, 4 nebo 5.
5. **Vyzkoušej** jedním čtecím voláním a výsledek člověku ukaž.
6. **Zapiš kartu** do Notionu (sekce 7).

Zápis do nástroje (vytvořit, změnit, smazat, odeslat) dělej jen po výslovném
souhlasu člověka v chatu, i když to napojení umožňuje.

## 3. Composio

- Člověk má účet a konektor Composio v appce (z prvního sezení).
- Vyhledej nástroj, spusť připojení a pošli člověku odkaz. Přihlásí se a povolí
  přístup v prohlížeči. Heslo ani klíč ti neposílá.
- Počkej na potvrzení připojení a vyzkoušej čtecí volání.
- Účet zdarma má omezený počet volání. Když si nejsi jistý, kolik zbývá, zeptej se
  člověka, ať se podívá do Composia.

## 4. Make API bridge

Bridge je scénář v Make, který přijme tvůj požadavek, zavolá API nástroje a vrátí
odpověď. Klíč k nástroji leží v Make, ty ho nikdy nevidíš.

**Než začneš stavět, spočítej operace (sekce 6).**

1. V Make si člověk založí připojení k nástroji (nebo uloží klíč) sám, v rozhraní Make.
   Řekni mu přesně, kde: Connections, případně modul HTTP s klíčem v hlavičce.
2. Postav scénář přes konektor Make: spouští se **na vyžádání přes konektor Make**
   (scénář jako nástroj), ne webhookem. Jeden modul s voláním API, vrácení odpovědi.
   Co nejméně modulů, každý stojí operaci. Když se webhooku vyhnout nejde, je jeho
   adresa tajný údaj stejně jako klíč: nepatří do chatu, do Notionu ani do repa.
3. Vstupy scénáře drž úzké: cesta v API, metoda, parametry. Když má být bridge jen
   pro čtení, povol jen čtecí metodu.
4. Zapni scénář a vyzkoušej ho jedním čtecím voláním.

Když si stavbou nejsi jistý, řekni to. Špatně postavený bridge spálí operace nebo
pustí zápis, který nikdo nechtěl.

## 5. Přímé volání API z počítače

Jen v session na počítači.

1. Klíč uloží **člověk sám**, v okně mimo appku, do souboru mimo repo
   (`<datová složka>\tajne\<nástroj>.txt`). Otevři mu samostatné okno PowerShellu přes
   `Start-Process` s příkazem, který se na klíč zeptá skrytě a uloží ho. Výstup okna nečti.
   ```powershell
   Start-Process powershell -ArgumentList '-NoExit','-Command',"New-Item -ItemType Directory -Force '<datová složka>\tajne' | Out-Null; `$s = Read-Host 'Vloz klic a stiskni Enter' -AsSecureString; [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR(`$s)) | Set-Content -NoNewline -Encoding ascii '<datová složka>\tajne\<nástroj>.txt'; 'Ulozeno, okno muzes zavrit.'"
   ```
2. Skript, který API volá, si klíč čte ze souboru a nikdy ho nevypisuje, ani do logu.
3. **Soubor s klíčem sám nikdy neotvírej, nečti ani nevypisuj**, ani při ladění.
   Ověřuješ jen, že existuje a není prázdný (`(Get-Item …).Length -gt 0`).
4. Složka `<datová složka>\tajne` nesmí být v žádném repu ani v synchronizované složce.
   `<datová složka>` je složka, kterou člověk určil pro svá data (proměnná
   `CLAUDE_DATA`); když ji neznáš, zeptej se.

Na kartě nástroje napiš, kde klíč leží (jen cestu), a že cesta funguje jen z počítače.

## 6. Make zdarma: operace

Účet zdarma má asi 1000 operací měsíčně. Jedno volání přes bridge stojí několik
operací (spuštění, volání API, odpověď).

- Před stavbou odhadni: volání měsíčně × operace na volání. Vyjde-li víc než
  zhruba polovina limitu, řekni to člověku dřív, než stavíš, a navrhni cestu 4
  nebo placený Make.
- Stahuj víc dat jedním voláním, ne po jednom záznamu.
- Co se čte často a nemění se, si ulož (Notion, soubor) a neptej se znovu.
- Scénáře, které běží samy podle času, žerou operace i bez tebe. Nezapínej je
  bez souhlasu člověka.

## 7. Karta nástroje v Notionu

Do **dokumentace nástrojů** v mozku (najdeš ji podle instrukcí člověka, viz
`notion-mozek`), `Typ` = Nástroj, název = název aplikace, jak ji člověk zná.
Když člověk mozek ještě nemá, napojení dokonči, pak mozek založ podle skillu
`notion-mozek` (sekce 2) a kartu zapiš tam. Do těla:

- kudy se na nástroj chodí (cesta ze sekce 1, název připojení nebo scénáře; nikdy adresa webhooku),
- co přes něj umíš číst a co zapisovat,
- co neumíš a proč,
- kolik operací stojí jedno volání (u Make),
- kde leží klíč (jen místo, nikdy hodnota).

## 8. Klíče a přístupy

- Klíč, heslo ani token nikdy do chatu, do paměti, do repa ani do Notionu.
  Když ti ho člověk pošle do chatu, řekni mu, ať ho v nástroji zruší a vytvoří nový.
- Kde to nástroj umí, chtěj klíč **jen pro čtení**. Zápis až když je opravdu potřeba.
- Přihlašuje se vždy člověk, v prohlížeči nebo v okně mimo appku.

## 9. Když napojení nefunguje

| Co se děje | Co s tím |
|---|---|
| konektor hlásí odpojeno nebo 401 | člověk ho znovu připojí v Settings → Connectors |
| Composio: nástroj hlásí neplatné připojení | spusť připojení znovu a pošli člověku odkaz |
| Make: scénář vrací chybu | přečti si poslední běh scénáře, oprav příčinu; neopakuj volání naslepo, každé stojí operace |
| Make: došly operace | řekni to člověku; do nového měsíce jdi cestou 4 nebo 5, nebo počkej |
| API vrací 429 (moc dotazů) | zpomal, stahuj po větších dávkách |

## Historie

- **v1.3** (3. 12. 2026) — dokumentace nástrojů se hledá podle instrukcí člověka, ne podle pevného názvu; když mozek není, založí se podle `notion-mozek`.
- **v1.2** (2. 12. 2026) — veřejná verze pro Jumpstart by Bara: vysvětlená datová složka pro klíče.
  🔎 3 kola review (společně pro čtyři převzaté skilly), čisté třetí. Opravilo: pokyny k zápisu do souborů skillu (pasti, skript, zdroje, styl) přesměrované do CLAUDE.md člověka a jeho složky nástrojů.
- **v1.1** (28. 11. 2026) — složka na klíče je v datové složce, kterou určil člověk, ne na pevné cestě.
- **v1.0** (28. 11. 2026) — první verze pro Jumpstart.
