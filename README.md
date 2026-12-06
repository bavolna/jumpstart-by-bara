# Jumpstart by Bara

Hotové skilly pro Clauda, které si přidáte do své Claude appky. Skill je návod,
podle kterého Claude dělá určitou práci pořád stejně dobře. Tady je najdete na
jednom místě a nové verze k vám dorazí bez stahování souborů.

## Co tu je

| Skill | K čemu je |
|---|---|
| `skill-publishing` | Pomůže vám vydávat vlastní skilly: zkontroluje je, nechá je nezávisle projít, uloží verzi na váš GitHub a dostane je do appky. |
| `notion-mozek` | Pravidla pro váš „mozek“ v Notionu: co kam patří, projekty, záznam práce, dokumentace nástrojů. |
| `nastroje` | Jak se Claude dostane k aplikaci nebo webu, se kterým pracujete, a jak napojit nový nástroj. |
| `deleguj-ai` | Dlouhé texty a rešerše předá Claude umělé inteligenci Gemini, aby šetřil svůj limit, a výsledek zkontroluje. |
| `video-editor` | Střih videa na počítači s Windows: krátká videa na výšku s titulky a sestřihy ze záběrů. |
| `english-practice` | Učitel angličtiny: povídáte si s Claudem (i hlasem), on opravuje, dělá cvičení z vašich chyb a lekce zapisuje do Notionu, Google dokumentu nebo jen do paměti. |

Svá nastavení (oslovení, složky, styl titulků) si skilly zapisují k vám do
počítače nebo do Claudovy paměti, ne do repa. Aktualizace skillu vám je proto
nepřepíše.

## Začněte tady: první nastavení

Máte Clauda nový, bez instrukcí? Napište mu do nové konverzace (v desktopové
appce v záložce Code, nebo na claude.ai):

> Přečti si soubor https://github.com/bavolna/jumpstart-by-bara/blob/main/nastaveni/START.md a proveď mě prvním nastavením.

Claude se vás zeptá, jak vás oslovovat a k čemu ho chcete používat, sepíše s vámi
**instrukce** (pravidla, podle kterých s vámi bude mluvit a pracovat) a ukáže
vám, kam je v nastavení claude.ai vložit. Na počítači vám připraví i složky
a nakonec s vámi přidá skilly níž.

## Jak si skilly přidat

Stačí to udělat jednou. Potřebujete účet na claude.ai s tarifem, který umí
pluginy a skilly. Na webu a v desktopové appce se to dělá **zvlášť**, každé
místo má svůj seznam.

### Na webu (claude.ai)

1. Otevřete [claude.ai](https://claude.ai) a v levém menu klikněte na **Plugins**.
   (Ve starším rozhraní je to **Customize → Plugins**.)
2. Vpravo nahoře klikněte na **Add** a vyberte **Add marketplace**.
3. Do pole napište `bavolna/jumpstart-by-bara`.
4. Zapněte přepínač **Sync automatically** (nové verze by pak měly chodit samy)
   a potvrďte tlačítkem **Sync**.
5. Ukáže se seznam skillů. U každého, který chcete, klikněte na **Add**.
6. Otevřete novou konverzaci a skill vyzkoušejte.

Když se appka zeptá na připojení GitHubu, připojte ho.

### V desktopové appce Claude

1. Otevřete **Plugins** (nebo **Customize → Plugins**).
2. Klikněte na **Add** → **Add marketplace** a napište `bavolna/jumpstart-by-bara`.
3. U každého skillu, který chcete, klikněte na **Add to this computer**.
4. Otevřete novou konverzaci.

## Jak skill použít

Napište Claudovi obyčejnou větou, co chcete, třeba „zkontroluj mi skill“ nebo
„ulož skill“. Claude si skill najde sám. Celé jméno skillu je dvakrát jeho
název s dvojtečkou, třeba `skill-publishing:skill-publishing`.

## Nová verze

- **Na webu** se zapnutým Sync automatically by měla přijít sama.
- **V desktopové appce** otevřete **Plugins**, u marketplace Jumpstart by Bara
  otevřete menu a klikněte na **Check for updates**.
- Novou verzi uvidíte v nové konverzaci.

## Co tu nenajdete

Repo je veřejné. Nejsou v něm žádná hesla, přístupy ani osobní údaje.
