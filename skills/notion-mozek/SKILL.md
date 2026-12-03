---
name: notion-mozek
description: "Pravidla pro mozek v Notionu (místo, kam Claude zapisuje projekty, know-how a co se udělalo): jak mozek najít, jak ho založit, když ještě není, co kam patří, jak se zakládá projekt, jak se píše log práce, jak se dokumentují pluginy a nástroje, pojmenování, a jak se do Notionu zapisuje bezpečně. Použij, když člověk řekne „zapiš to do Notionu“, „zapiš do logu“, „založ na to projekt“, „kam to patří v mozku“, „co máme k tématu X v Notionu“, „kde jsme skončili s projektem X“, „založ mi databázi na X“, „založ mi mozek“, „udělej mi deník“, „přidej kartu nástroje“, „ukliď mozek“, nebo na začátku větší práce, kdy je potřeba zjistit, co už je zapsané. Použij taky pokaždé, když se má v mozku založit nová stránka nebo databáze, než ji založíš."
---

# Mozek v Notionu

Notion je místo, kde je zapsané, co platí. Claude si v něm staví mozek, člověk se
do něj dívá. Tenhle skill říká, jak mozek najít a založit, co kam patří a jak
zapisovat, aby se v tom dalo vyznat i za půl roku.

## 1. Mapa a kde mozek najdeš

Mozek má kořenovou stránku a pod ní čtyři části. Názvy si volí člověk, proto
v tomhle skillu píšu o **rolích**. Výchozí názvy jsou jen návrh při zakládání.

| Role | Co to je | Výchozí název (návrh) |
|---|---|---|
| **kořen mozku** | rozcestník, needituje se | „Mozek“ nebo „<jméno> – mozek“ |
| **osobní stránka** | osobní věci člověka | Osobní |
| **databáze projektů** | co se buduje | Projekty |
| **log práce** | databáze: co se udělalo | Log práce |
| **dokumentace nástrojů** | databáze: skilly, konektory, nástroje, automatizace | Pluginy a nástroje – dokumentace |

**Kde mozek je, říkají instrukce člověka**, oddíl „Notion = mozek“: řádky
`Mozek: <název>, <odkaz>` a pod ním názvy a odkazy částí. Na počítači je najdeš
v `~/.claude/CLAUDE.md`, jinde v instrukcích, které vidíš na začátku konverzace.
Mozek hledej podle těch odkazů, ne podle názvu.

- **Řádek `Mozek:` v instrukcích je:** jdi podle něj. Když odkaz nefunguje (stránka
  přesunutá, smazaná, konektor ji nevidí), řekni to člověku a neopravuj nic naslepo.
- **Řádek chybí:** nejdřív v Notionu vyhledej, jestli tam mozek není (třeba „mozek“,
  „AI Command Center“, „Projekty“, „Log práce“). Pak se zeptej, jestli si už takové
  místo vede a jak se jmenuje. Když ano, najdi ho, ověř s člověkem, že je to ono, a doplň řádky do instrukcí
  (sekce 2, krok 6). Když ne, založ mozek podle sekce 2.

## 2. Když mozek ještě není

Nezačínej otázkou, jestli mozek chce. Nejdřív mu obyčejně vysvětli, proč ho
potřebuješ, třeba takhle:

> Hodilo by se mi mít vlastní Wikipedii: prostor, kam budu zapisovat všechno, co
> spolu uděláme. Budeme si tam psát projekty, veškeré vědění, postupy, prostě
> všechno. Díky tomu nezačínám pokaždé od nuly a ty vidíš, co jsem udělal.

Pak:

1. **Notion konektor.** Ověř, že máš Notion konektor a vidíš do Notionu. Když ne,
   proveď člověka připojením: claude.ai → Settings → Connectors → Notion. Kliká
   člověk, ty ne, ani přes prohlížeč. Když nemá účet v Notionu, řekni mu, že si ho
   založí sám zdarma na notion.so, a mozek dokonči, až ho bude mít.
2. **Název kořene.** Domluv se s člověkem, jak se mozek bude jmenovat. Nabídni dva
   tři návrhy, rozhoduje on.
3. **Návrh struktury.** Ukaž mu celý návrh, než cokoli založíš: kořen, čtyři části
   z mapy s názvy, které si zvolil, a u databází pole podle sekcí 5–7. Kořen bude
   soukromá stránka v jeho Notionu (nejvyšší úroveň), pokud neřekne jinam.
   Počkej na souhlas. Struktura mozku se mění jen po domluvě.
4. **Než založíš, vyhledej**, jestli v Notionu stránka se stejným názvem už není.
   Když je, ukaž ji člověku a zeptej se, jestli navázat na ni.
5. **Založ:** kořen, pod ním osobní stránku, databázi projektů, log práce
   (s polem Projekt propojeným na databázi projektů) a dokumentaci nástrojů.
   Na kořen napiš krátký rozcestník: co je která část a odkaz na ni.
6. **Zapiš mozek do instrukcí**: celý oddíl „Notion = mozek“ ze šablony
   (`nastaveni/instrukce-pro-clauda.md` v repu Jumpstart by Bara), tedy tyhle
   řádky se skutečnými názvy a odkazy i obě pravidla pod nimi:
   ```
   - Mozek: <název kořene>, <odkaz>
   - Projekty: <název>, <odkaz> · Log práce: <název>, <odkaz>
   - Dokumentace nástrojů: <název>, <odkaz> · Osobní: <název>, <odkaz>
   - Notion je místo, kde je zapsané, co platí. Na začátku větší práce se podívej,
     co k tématu už v mozku je (skill notion-mozek).
   - Na konci větší práce zapiš krátký záznam do logu práce.
   ```
   - **Když instrukce teprve vznikají (první nastavení)**, dej oddíl jen do návrhu
     instrukcí. Ukládá se a vkládá až s nimi.
   - **Na počítači** to zapiš do `~/.claude/CLAUDE.md` mezi značky
     `<!-- instrukce: začátek -->` a `<!-- instrukce: konec -->` (když značky chybí,
     dej je s oddílem na začátek souboru). Co je jinde v souboru, nech, jak je.
   - **Na claude.ai vkládá člověk.** Pošli mu celé upravené instrukce v jednom bloku
     a proveď ho vložením (Settings → Instructions for Claude). Ty tam neklikáš.
   - Když běžíš mimo počítač, zápis do `CLAUDE.md` počká na session na počítači.
     Řekni to člověku.
7. **Pošli člověku odkaz** na kořen mozku.

## 3. Co kam patří

| Co mám | Kam |
|---|---|
| něco se buduje a má to začátek a konec | karta v **databázi projektů** |
| udělal jsem větší kus práce | záznam v **logu práce** |
| nový nebo změněný skill | karta v **dokumentaci nástrojů** (dělá `skill-publishing`) |
| nově napojený nástroj | karta v **dokumentaci nástrojů** (dělá skill `nastroje`) |
| osobní věc člověka (deník, učení, zdraví, domácnost) | pod **osobní stránkou** |
| podklady, rešerše, know-how k projektu | tělo karty projektu nebo podstránka pod ní |
| heslo, klíč, token | **nikam** |

Opakovaná práce projekt nepotřebuje. Ta má skill a záznam v logu.

## 4. Než něco založíš

- **Nová stránka pod existující kartou nebo záznam v databázi:** založ rovnou.
- **Nová databáze, nová stránka nejvyšší úrovně, nový sloupec v databázi:** nejdřív
  navrhni člověku (název, kam, k čemu, jaká pole) a počkej na souhlas. Struktura
  mozku se mění jen po domluvě.
- Před založením vždy vyhledej, jestli totéž už neexistuje pod jiným názvem.
- **Kořen mozku** needituj. Jedinou výjimkou je odkaz na novou věc nejvyšší
  úrovně, kterou člověk schválil.
- Když člověk část mozku přejmenuje nebo přesune, oprav řádky v instrukcích
  (sekce 2, krok 6) na obou místech. Na claude.ai je vloží člověk, ty ho jen provedeš.

## 5. Databáze projektů

Pole: Název, Stav (Backlog · Rozpracováno · K rozhodnutí · Odloženo · Hotovo · Zrušeno),
Další krok, Poslední změna, Log práce.

Tělo karty má odpovědět na tři otázky, když se k projektu někdo po čase vrátí:

1. **Cíl:** co má na konci existovat.
2. **Rozhodnutí:** co člověk rozhodl, s datem. Nová rozhodnutí přidávej, stará
   nepřepisuj. Když rozhodnutí přestalo platit, napiš k němu, čím bylo nahrazeno.
3. **Kde co je:** odkazy na soubory, repo, složky.

Po každé práci na projektu aktualizuj **Další krok** (jedna věta) a **Stav**.

## 6. Log práce

Na konci větší práce zapiš jeden záznam: Název (co se dělalo, jednou větou), Datum,
Projekt (když k nějakému patří), Výsledek (odkaz nebo místo, kde výstup je).
Do těla tři odrážky: co je hotové, co zbývá, na co si dát příště pozor.

Drobnosti do logu nepiš. Když si nejsi jistý, jestli záznam stojí za to, zeptej se.
Pokud má člověk v instrukcích „do logu jen na můj pokyn“, platí jeho instrukce.

## 7. Dokumentace nástrojů

Pole: Název, Typ (Skill · Konektor · Nástroj · Automatizace), Stav (Aktivní ·
Rozpracované · Vyřazené), Verze, K čemu je, Spouštěcí fráze, Popis změny,
Poslední změna, GitHub.

**Pojmenování:**

- **Skill:** přesný název skillu, stejný jako složka v repu a jako v appce
  (`strih-videa`).
- **Konektor:** název služby, jak ji ukazuje appka (`Gmail`).
- **Nástroj:** název aplikace nebo webu, jak ho člověk zná (`Fakturoid`).
- **Automatizace:** co dělá + kde běží (`Týdenní přehled – Make`).

Co se přestalo používat, nemaž: nastav Stav na Vyřazené a do Popisu změny napiš proč.

## 8. Osobní

Pod **osobní stránkou** zakládej stránky a databáze, až o ně člověk řekne (deník,
lekce angličtiny, cokoli). Platí sekce 4: databázi nejdřív navrhni. Když k databázi
patří skill, dej na ni odkaz na jeho kartu v dokumentaci nástrojů.

Osobní věci jsou soukromé. Nepřenášej je do projektů, do logu ani do sdílených stránek.

## 9. Jak zapisovat bezpečně

- **Než přepíšeš existující stránku, načti si její aktuální znění.** Nikdy naslepo,
  obzvlášť když od posledního čtení uběhlo víc než pár minut.
- Měň jen to, co se má změnit. Zbytek stránky nech, jak je.
- Nic nemaž bez výslovného souhlasu člověka. Místo mazání navrhni přesun nebo stav
  Vyřazené / Zrušeno.
- **Než zapíšeš do stránky, kterou vidí i někdo jiný, zkontroluj, kdo ji vidí.**
  Do sdílené stránky nepiš poznámky, které jsou jen pro člověka.
- Hesla, klíče a tokeny do Notionu nikdy.
- Po zápisu pošli člověku odkaz na stránku. Dlouhý text mu do chatu neopakuj.

### Řádek, který začíná datem nebo číslem s tečkou

Notion bere řádek nebo odrážku začínající číslem a tečkou („18. 10. 2026 jsme…“,
„- 1. 10. schůzka“) jako číslovaný seznam. Text se rozpadne do vnořených seznamů
a část se může ztratit.

- **Datum na začátku piš tučně:** `**18. 10. 2026** — text`, v odrážce
  `- **18. 10. 2026** — text`. Totéž u jiného čísla s tečkou na začátku („3. kolo“).
- Když tučné písmo nejde použít (přenášíš cizí text doslova), dej před číslo
  neviditelnou mezeru U+200B.
- Zpětné lomítko (`18\. 10.`) ani pevná mezera za tečkou nepomůžou.
- Skutečný číslovaný seznam (1., 2., 3. pod sebou) piš normálně.
- Po zápisu stránku načti a zkontroluj: prázdná odrážka, pod kterou je „1.“,
  znamená, že se řádek rozpadl. Oprav ho a ověř, že text nechybí.

### Co nejde přes Notion konektor

Některé věci konektor neumí: nastavit šablonu databáze jako výchozí, upravit pohledy
a jejich filtry, některá nastavení databáze. Nenechávej je na člověku.

- **Udělej to klikáním v Notionu přes Claude in Chrome**, pokud ho máš (session na
  počítači). Otevři si novou kartu, na konci zavři jen ji. Platí sekce 4: strukturu
  měníš jen po domluvě.
- Když Claude in Chrome nemáš (cloud, mobil), řekni člověku, co zbývá, a nabídni,
  že to doklikáš ze session na počítači.
- Když Notion věc nenabízí ani v rozhraní, řekni to a udělej nejbližší náhradu.
  Příklad: výchozí hodnotu u pole typu výběr Notion nemá; náhradou je výchozí
  šablona databáze s předvyplněnou hodnotou (šablonu založíš konektorem, jako
  výchozí ji nastavíš klikáním).
- Po klikání ověř výsledek: co konektor přečte, načti konektorem; co nevidí
  (výchozí šablona, filtr pohledu), ověř pohledem v prohlížeči.

## 10. Na začátku větší práce

1. Vyhledej v mozku, co k tématu už je: karta projektu, záznamy v logu, karta nástroje.
2. Když karta projektu existuje, přečti si Další krok a Rozhodnutí a navaž na ně.
3. Když něco v mozku odporuje tomu, co člověk říká teď, platí to, co říká teď.
   Řekni mu o rozporu a po práci mozek oprav.

## Historie

- **v1.4** (3. 12. 2026) — mozek nemá pevný název: člověk si název kořene zvolí,
  skill ho najde podle řádku `Mozek:` v instrukcích. Nová sekce 2: založení mozku,
  když ještě není (vysvětlit proč, domluvit název, návrh struktury, zápis do
  instrukcí). Části mozku popsané rolemi, výchozí názvy jen jako návrh. Vypuštěná
  stránka „Jumpstart – checklist“ (veřejné první nastavení ji nepoužívá).
  🔎 2 kola review (spolu s nastroje v1.3 a prvním nastavením), čisté druhé. Opravilo:
  do instrukcí se zapisuje celý oddíl i s pravidly; plná adresa skillu ve START.md.
- **v1.3** (2. 12. 2026) — veřejná verze pro Jumpstart by Bara, obsah beze změny.
  🔎 3 kola review (společně pro čtyři převzaté skilly), čisté třetí. Opravilo: pokyny k zápisu do souborů skillu (pasti, skript, zdroje, styl) přesměrované do CLAUDE.md člověka a jeho složky nástrojů.
- **v1.2** (28. 11. 2026) — sekce 8: co nejde přes Notion konektor, udělá Claude
  klikáním přes Claude in Chrome; když to Notion neumí vůbec, nejbližší náhrada.
  Podle prvního ostrého použití. 🔎 2 kola review, čisté první i druhé.
- **v1.1** (28. 11. 2026) — sekce 8: řádek začínající datem nebo číslem s tečkou
  se v Notionu rozpadne na číslovaný seznam; datum psát tučně.
- **v1.0** (28. 11. 2026) — první verze pro Jumpstart.
