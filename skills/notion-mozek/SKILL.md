---
name: notion-mozek
description: "Pravidla pro mozek v Notionu (AI Command Center): co kam patří, jak se zakládá projekt, jak se píše log práce, jak se dokumentují pluginy a nástroje, pojmenování, a jak se do Notionu zapisuje bezpečně. Použij, když člověk řekne „zapiš to do Notionu“, „zapiš do logu“, „založ na to projekt“, „kam to patří v mozku“, „co máme k tématu X v Notionu“, „kde jsme skončili s projektem X“, „založ mi databázi na X“, „udělej mi deník“, „přidej kartu nástroje“, „ukliď mozek“, nebo na začátku větší práce, kdy je potřeba zjistit, co už je zapsané. Použij taky pokaždé, když se má v mozku založit nová stránka nebo databáze, než ji založíš."
---

# Mozek v Notionu

Notion je místo, kde je zapsané, co platí. Claude si v něm staví mozek, člověk se
do něj dívá. Tenhle skill říká, co kam patří a jak zapisovat, aby se v tom dalo
vyznat i za půl roku.

## 1. Mapa

```
AI Command Center                          rozcestník, needituje se
├── Osobní                                 osobní věci člověka
├── Projekty                               databáze: co se buduje
├── Log práce                              databáze: co se udělalo
├── Pluginy a nástroje – dokumentace       databáze: skilly, konektory, nástroje, automatizace
└── Jumpstart – checklist                  stav prvního nastavení
```

Kde mozek leží, najdeš Notion vyhledáváním podle názvu „AI Command Center“.
Když ho nenajdeš, zeptej se člověka. Nový mozek nezakládej.

## 2. Co kam patří

| Co mám | Kam |
|---|---|
| něco se buduje a má to začátek a konec | karta v **Projekty** |
| udělal jsem větší kus práce | záznam v **Log práce** |
| nový nebo změněný skill | karta v **Pluginy a nástroje** (dělá `skill-publishing`) |
| nově napojený nástroj | karta v **Pluginy a nástroje** (dělá skill `nastroje`) |
| osobní věc člověka (deník, učení, zdraví, domácnost) | pod **Osobní** |
| podklady, rešerše, know-how k projektu | tělo karty projektu nebo podstránka pod ní |
| heslo, klíč, token | **nikam** |

Opakovaná práce projekt nepotřebuje. Ta má skill a záznam v logu.

## 3. Než něco založíš

- **Nová stránka pod existující kartou nebo záznam v databázi:** založ rovnou.
- **Nová databáze, nová stránka nejvyšší úrovně, nový sloupec v databázi:** nejdřív
  navrhni člověku (název, kam, k čemu, jaká pole) a počkej na souhlas. Struktura
  mozku se mění jen po domluvě.
- Před založením vždy vyhledej, jestli totéž už neexistuje pod jiným názvem.
- **AI Command Center** needituj. Jedinou výjimkou je odkaz na novou věc nejvyšší
  úrovně, kterou člověk schválil.

## 4. Projekty

Pole: Název, Stav (Backlog · Rozpracováno · K rozhodnutí · Odloženo · Hotovo · Zrušeno),
Další krok, Poslední změna, Log práce.

Tělo karty má odpovědět na tři otázky, když se k projektu někdo po čase vrátí:

1. **Cíl:** co má na konci existovat.
2. **Rozhodnutí:** co člověk rozhodl, s datem. Nová rozhodnutí přidávej, stará
   nepřepisuj. Když rozhodnutí přestalo platit, napiš k němu, čím bylo nahrazeno.
3. **Kde co je:** odkazy na soubory, repo, složky.

Po každé práci na projektu aktualizuj **Další krok** (jedna věta) a **Stav**.

## 5. Log práce

Na konci větší práce zapiš jeden záznam: Název (co se dělalo, jednou větou), Datum,
Projekt (když k nějakému patří), Výsledek (odkaz nebo místo, kde výstup je).
Do těla tři odrážky: co je hotové, co zbývá, na co si dát příště pozor.

Drobnosti do logu nepiš. Když si nejsi jistý, jestli záznam stojí za to, zeptej se.
Pokud má člověk v instrukcích „do logu jen na můj pokyn“, platí jeho instrukce.

## 6. Pluginy a nástroje – dokumentace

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

## 7. Osobní

Pod **Osobní** zakládej stránky a databáze, až o ně člověk řekne (deník, lekce
angličtiny, cokoli). Platí sekce 3: databázi nejdřív navrhni. Když k databázi patří
skill, dej na ni odkaz na jeho kartu v Pluginy a nástroje.

Osobní věci jsou soukromé. Nepřenášej je do projektů, do logu ani do sdílených stránek.

## 8. Jak zapisovat bezpečně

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
  počítači). Otevři si novou kartu, na konci zavři jen ji. Platí sekce 3: strukturu
  měníš jen po domluvě.
- Když Claude in Chrome nemáš (cloud, mobil), řekni člověku, co zbývá, a nabídni,
  že to doklikáš ze session na počítači.
- Když Notion věc nenabízí ani v rozhraní, řekni to a udělej nejbližší náhradu.
  Příklad: výchozí hodnotu u pole typu výběr Notion nemá; náhradou je výchozí
  šablona databáze s předvyplněnou hodnotou (šablonu založíš konektorem, jako
  výchozí ji nastavíš klikáním).
- Po klikání ověř výsledek: co konektor přečte, načti konektorem; co nevidí
  (výchozí šablona, filtr pohledu), ověř pohledem v prohlížeči.

## 9. Na začátku větší práce

1. Vyhledej v mozku, co k tématu už je: karta projektu, záznamy v logu, karta nástroje.
2. Když karta projektu existuje, přečti si Další krok a Rozhodnutí a navaž na ně.
3. Když něco v mozku odporuje tomu, co člověk říká teď, platí to, co říká teď.
   Řekni mu o rozporu a po práci mozek oprav.

## Historie

- **v1.3** (2. 12. 2026) — veřejná verze pro Jumpstart by Bara, obsah beze změny.
  🔎 3 kola review (společně pro čtyři převzaté skilly), čisté třetí. Opravilo: pokyny k zápisu do souborů skillu (pasti, skript, zdroje, styl) přesměrované do CLAUDE.md člověka a jeho složky nástrojů.
- **v1.2** (28. 11. 2026) — sekce 8: co nejde přes Notion konektor, udělá Claude
  klikáním přes Claude in Chrome; když to Notion neumí vůbec, nejbližší náhrada.
  Podle prvního ostrého použití. 🔎 2 kola review, čisté první i druhé.
- **v1.1** (28. 11. 2026) — sekce 8: řádek začínající datem nebo číslem s tečkou
  se v Notionu rozpadne na číslovaný seznam; datum psát tučně.
- **v1.0** (28. 11. 2026) — první verze pro Jumpstart.
