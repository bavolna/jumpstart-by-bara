# Kam se ukládá: Notion, Google, bez úložiště

Názvy sekcí a polí jsou anglicky (je to učebnice angličtiny) a skill se na ně
odkazuje. Neměň je. Název stránky nebo dokumentu si volí člověk.

## Řádky v Claudově paměti (vždy)

Paměť drží nanejvýš tyhle řádky. Každý přepisuj celý, nepřidávej druhý stejného druhu.

```
English practice – settings: level <A2/B1/B2/C1> · calibration <on/done> · <American/British> · corrections: <right away/main only/at the end> · explanations: <English/Czech> · records: <Notion/Google/none> <odkaz na stránku nebo dokument> · diary: <yes/no> · exercises: <seznam>
English – next call: <nejvýš 3–4 položky Focus> · thread: <jedno neutrální téma k navázání>
English – wrap-up pending: call <YYYY-MM-DD> – <téma>
English – recurring mistakes: <jen bez úložiště: nejvýš 8 krátkých položek>
```

- `settings` zapisuje první nastavení, mění se na pokyn člověka nebo po jeho
  souhlasu (odhadnutá úroveň, konec kalibrace). Odkaz je jen jeden, na stránku
  nebo dokument; databáze, tabulku a deník najdeš přes 📚 Databases / 📚 Links.
  Když se řádek nevejde do paměti, zkrať slova, odkaz nech.
- `next call` přepisuje wrap-up. Žádné osobní detaily, jen témata a jazykové cíle.
- `wrap-up pending` zapisuje start hovoru, maže wrap-up. Může jich být víc (víc
  nedodělaných hovorů), každý pro jeden hovor.
- `recurring mistakes` jen bez úložiště: nejčastější chyby, nejstarší vypadne.

## Notion

**Kam:** pod osobní stránku mozku. Kde mozek je, říkají instrukce člověka
(řádky `Mozek:` a `Osobní:`, skill `notion-mozek`). Když mozek nemá, vyhledej
v Notionu, co se hodí, a zeptej se, kam stránku dát; bez odpovědi navrhni soukromou
stránku nejvyšší úrovně. Celý mozek kvůli angličtině nezakládej.

**Stránka** (název podle člověka, třeba „English Practice“ nebo „Cvičení angličtiny“),
nadpisy v tomhle pořadí:

- ⚙️ Settings — totéž co řádek nastavení v paměti, po položkách.
- 📌 How to start and end — tahák z prvního nastavení (krok 4).
- 🔁 Recently — 3–5 posledních témat nebo otevřených vláken, každé jako řádek,
  na který se dá příště zeptat.
- 🎯 Focus next time — na co se příště zaměřit.
- 👪 Others — podsekce pro každého dalšího člověka z hovorů.
- 📚 Databases — odkazy na databáze.

**Databáze Lessons** (pod stránkou), jeden řádek za lekci, v těle celá analýza:

| Pole | Typ | Obsah |
|---|---|---|
| Lesson | název | `YYYY-MM-DD – téma` |
| Date | datum | den hovoru |
| Kind | výběr | Conversation · Practice |
| Topic | text | jedna věta |
| Main mistakes | text | krátký výčet |
| Focus next time | text | |
| Insights | text | dvě tři věty |
| Calibration | text | jen během kalibrace |

**Databáze Mistakes & words**, jeden řádek za chybu, nové slovo nebo nice to know:

| Pole | Typ | Obsah |
|---|---|---|
| Said | název | celá věta, jak ji řekl; u nového slova slovo |
| Better | text | lepší znění |
| Why | text | jeden řádek proč |
| Kind | výběr | Mistake · New word · Nice to know |
| Type | výběr | grammar · vocabulary · collocation · word order · pronunciation · register · other |
| Times seen | číslo | kolikrát se objevila |
| Last seen | datum | den posledního hovoru, kde se objevila |
| Status | výběr | New · Practising · Solid |
| Lesson | relace na Lessons (víc hodnot) | lekce, kde se objevila |

Pohledy: **To practise** (Status není Solid, řazení Times seen a pak Last seen
sestupně) a **All**. Když konektor pohled založit neumí, řekni to člověku a čti
databázi s tímhle filtrem a řazením.

**Databáze Diary** (jen když chce deník a nemá vlastní): pod osobní stránkou mozku
vedle stránky angličtiny, ne pod ní, ať je deník od lekcí oddělený (bez mozku tam,
kam řekne člověk). Pole Entry (název, krátce o čem), Date, v těle zápis. Odkaz na
ni dej do 📚 Databases. Když už si deník v Notionu vede, zeptej se, jestli psát
tam, drž se jeho tvaru a odkaz na něj dej taky do 📚 Databases.

## Google

Potřebuje Google konektory, které umí měnit **obsah** dokumentu a tabulky
(claude.ai → Settings → Connectors; připojuje člověk). Podle názvu nástroje to
nepoznáš: při nastavení do založeného dokumentu i tabulky zkušebně zapiš řádek
a zase ho smaž. Když to nejde, řekni to, nic dalšího nezakládej a nabídni Notion
nebo režim bez úložiště. Text k ručnímu vkládání nenabízej, po pár lekcích se
v tom člověk ztratí. Když zápis později selže, nezakládej nový dokument: řekni to
a analýzu nech v chatu.

**Dokument** (název podle člověka), sekce v tomhle pořadí:

- ⚙️ Settings, 📌 How to start and end, 🔁 Recently, 🎯 Focus next time,
  👪 Others: stejně jako v Notionu.
- 📚 Links — odkaz na tabulku chyb a na deník.
- 🗣️ Lessons — nejnovější nahoře: nadpis `YYYY-MM-DD – téma`, pod ním celá analýza.

**Tabulka** (Google Sheets) „<název> – Mistakes & words“, jeden list, v prvním
řádku sloupce Said · Better · Why · Kind · Type · Times seen · Last seen · Status ·
Lessons (data lekcí oddělená čárkou). Významy jako v Notionu.

**Deník:** samostatný dokument „<název> – Diary“, nejnovější zápis nahoře, nadpis
s datem.

## Bez úložiště

Jen paměť (řádky výš). Analýza zůstane v chatu po hovoru, člověk si ji může
zkopírovat. Pokrok je vidět jen z řádku `recurring mistakes`, řekni to člověku,
když se ptá na pokrok. Deník bez úložiště není.
