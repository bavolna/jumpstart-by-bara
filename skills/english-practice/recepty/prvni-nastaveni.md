# Recept: první nastavení

Běží v textovém chatu, v jazyce, kterým člověk píše (obvykle česky). Ptej se po
jedné nebo dvou otázkách, ne formulářem. Co člověk neví, nastav na výchozí a řekni,
že se to dá kdykoli změnit.

## 0. Než začneš

- **Paměť.** Zkus si přečíst a zapsat řádek do paměti. Když to nejde, paměť je
  vypnutá: proveď člověka zapnutím (claude.ai → Settings → Capabilities, část
  Memory; kliká on, ty ne). Když ji zapnout nechce, řekni mu, co tím ztrácí
  (v hlasovém režimu nebudeš znát nastavení ani cíle, datum lekce budeš jen
  odhadovat) a pokračuj. Bez paměti pak na každém startu v textu najdi záznamy
  vyhledáním a nastavení čti z ⚙️ Settings.
- **Běžný chat, ne projekt.** Projekt na claude.ai má vlastní paměť, nastavení
  z něj by v běžném chatu (kde lekce běží) nebylo vidět. Když běžíš v projektu,
  řekni mu, ať nastavení spustí v běžném chatu.
- **Už to někdy měl?** Vždy nejdřív vyhledej jeho záznamy (Notion, Disk: „English“,
  „angličtina“, „⚙️ Settings“). Najdeš je: načti ⚙️ Settings, zapiš řádek do
  paměti, ověř s ním, že sedí, a hotovo. Jinak pokračuj krokem 1.

## 1. Otázky

1. **Úroveň:** „Jak bys popsal svou angličtinu?“ Nabídni: začínám (A1–A2) ·
   domluvím se v běžných situacích (B1) · mluvím plynule, ale s chybami (B2) ·
   skoro jako rodilý mluvčí (C1 a výš). Neví? Odhadneš v prvních hovorech.
2. **Americká, nebo britská angličtina?** Neví: americká.
3. **Opravy:** hned v hovoru (výchozí) · jen to hlavní · až na konci hovoru.
4. **Vysvětlení:** anglicky, nebo česky. Výchozí do B1 česky, od B2 anglicky.
5. **Cvičení**, která ho lákají (víc možností, `recepty/practice.md`): konverzační
   dril · klikací kvíz · kartičky se slovíčky · psací úkol. Další typ si může
   přidat kdykoli.
6. **Kam ukládat záznamy.** Navrhni podle toho, co má:
   - **Notion** (doporuč, když má Notion konektor, nejvíc když už má mozek):
     stránka s přehledem a dvě databáze, lekce a chyby se slovíčky. Nejlépe se
     z toho dělají cvičení a je vidět pokrok.
   - **Google:** dokument s přehledem a lekcemi a Google tabulka s chybami
     a slovíčky.
   - **Bez úložiště:** jen krátké cíle v paměti, analýza zůstane v chatu.
7. **Deník** (jen s Notionem nebo Googlem): „Při rozhovorech se často dostaneme
   k osobním tématům. Chceš si vedle lekcí vést i deníček, kam ti zapíšu myšlenky,
   které se mnou sdílíš? Lekce budou dál jen o angličtině.“

## 2. Založení záznamů

Tvar a pole: `reference/ulozeni.md`.

**Notion:**
1. Ověř, že vidíš do Notionu. Když ne, proveď člověka připojením konektoru
   (claude.ai → Settings → Connectors → Notion); kliká on, ty ne.
2. Zeptej se na název stránky. Nabídni dva tři návrhy („English Practice“,
   „Cvičení angličtiny“, „Angličtina“), rozhoduje on.
3. Najdi místo (`reference/ulozeni.md`, Notion, Kam).
4. Ukaž celý návrh, než cokoli založíš: kde stránka bude, její sekce, databáze
   a jejich pole, případně deník. Počkej na souhlas.
5. Vyhledej, jestli stejná stránka už není. Když je, ukaž ji a zeptej se, jestli
   navázat na ni.
6. Založ stránku, databáze (relace Lesson míří na Lessons), pohledy a případně
   deník. Do 📚 Databases dej odkazy.

**Google:** zeptej se na název, založ dokument a zkušebním zápisem ověř, že ho
umíš upravit (`reference/ulozeni.md`, Google). Teprve pak totéž s tabulkou chyb
a případně deníkem.

**Bez úložiště:** nic nezakládáš.

## 3. Uložení nastavení

Zapiš řádek `English practice – settings: …` do paměti (tvar v
`reference/ulozeni.md`) s odkazem na stránku nebo dokument a s calibration on. Když má záznamy,
zapiš totéž do ⚙️ Settings. Pošli mu odkaz na stránku nebo dokument.

## 4. Tahák: jak lekci spustit a ukončit

Řekni mu ho česky a stejný text dej do 📌 How to start and end:

> **Lekce:**
> 1. Otevři novou běžnou konverzaci na claude.ai (ne v projektu, projekty hlasový
>    režim nemají).
> 2. Napiš nebo nadiktuj třeba „let's practice English“ nebo „pojďme trénovat
>    angličtinu“ a počkej, až odpovím. Tím se načte tenhle skill.
> 3. Teprve pak zapni hlasový režim a mluv.
> 4. Na konci řekni „let's finish for now“. Řeknu ti krátce hlavní opravy a nová slova.
> 5. Ukonči hlasový režim a ve **stejné** konverzaci napiš „do whatever you need
>    to do“ (nebo „zapiš lekci“). Zapíšu lekci. Bez tohohle kroku se nic neuloží.
>
> **Cvičení:** kdykoli v textu „procvič mi chyby z angličtiny“ nebo „English quiz“.
> **Změna nastavení:** „změň nastavení angličtiny“.

Bez úložiště mu doporuč, ať si tahák uloží (třeba do poznámek v telefonu).

Když nastavení běželo na začátku, nabídni, že první lekci můžete začít hned: ať
napíše úvodní větu a zapne hlas. Když běželo až po hovoru (wrap-up), pokračuj
rovnou zápisem lekce.
