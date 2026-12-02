# Velký text: shrnutí, hledání a citace (Gemini)

Úlohy, kde se hodně čte a málo píše: shrň dlouhý dokument, najdi v pravidlech
hry, jak se řeší konkrétní situace, vytáhni citace k tématu, porovnej dvě
verze nebo víc dokumentů, udělej seznam témat. Tady se hodí dlouhé kontextové
okno Gemini.

## Postup

1. **Smí ten text k jiné AI?** Projdi sekci „Co do jiné AI nikdy neposílat“
   v `SKILL.md`. Důvěrný dokument jen se souhlasem člověka, osobní údaje
   cizích lidí vyjmi.
2. **Připrav vstup.** Text ulož do `<pracovní složka pro Gemini>\<úloha>\`
   jako `.md` nebo `.txt`. PDF podle `nastroje/gemini.md` (sekce PDF): když ho
   Gemini nepřečte spolehlivě, převeď na text se zachovanými čísly stran.
   Víc dokumentů = víc souborů se srozumitelnými názvy.
3. **Napiš zadání do souboru** (Write, UTF-8). Dobré zadání říká:
   - „Přečti soubor …“ s plnou cestou (u víc souborů všechny),
   - co přesně chceš a pro koho (rozsah, jazyk, tvar: body, tabulka, odstavce),
   - **u každého tvrzení místo ve zdroji**: číslo strany, kapitolu nebo nadpis,
   - citace **doslova, v jazyce originálu**, každou na vlastním řádku
     v „…“ s místem ve zdroji; překlad nebo výklad odděleně pod ní,
   - „Když odpověď v textu není, napiš, že tam není. Nic nedomýšlej.“,
   - „Když tě zablokuje filtr, nic neobcházej a slova nenahrazuj; vrať, co
     máš, a napiš, který úsek neprošel.“
4. **Zavolej** `scripts/gemini.ps1` s `-ZadaniSoubor` a `-Vystup` do stejné
   složky úlohy. Model výchozí, u víc dokumentů nebo jemného hledání silnější.
5. **Ověř** (povinné, než výsledek použiješ):
   - citace strojově:
     `node "<složka skillu>\scripts\over-citace.mjs" <zdroj> <výstup>`
     Hledá text v „…“ ve zdroji bez ohledu na uvozovky, mezery, značky seznamu
     a časy; exit 1 = něco nesedí. Bere každý řádek, který obsahuje „. Komentář
     s „…“ na vlastním řádku proto vyjde jako NE: takový řádek přeskoč.
     Počet zkontrolovaných porovnej s počtem citací, řádek s jinými uvozovkami
     skript nevidí. Co nesedí doslova, vyhoď nebo oprav podle zdroje.
   - místa ve zdroji (strana, kapitola): skript je nekontroluje, namátkou si
     je otevři,
   - shrnutí: aspoň tři tvrzení z různých částí dokumentu včetně konce najdi
     ve zdroji sám; čísla, termíny, podmínky a výjimky zkontroluj všechny,
     na kterých něco stojí,
   - délku a opakování: když je výstup podezřele dlouhý nebo krátký, hledej
     zopakovaný nebo chybějící blok.
6. **Podej výsledek** s větou, co dělalo Gemini a co jsi ověřil. Co ověřit
   nešlo, označ.
7. **Ukliď:** složku úlohy po práci smaž, pokud v ní není výstup, který si
   člověk chce nechat.

## Pravidla her a podobné příručky

- Ptej se konkrétně („jak se vyhodnocuje remíza při …“), ne „shrň pravidla“.
  U shrnutí celých pravidel chtěj strukturu podle kapitol originálu.
- Odpověď na spornou situaci vždy s doslovnou citací pravidla a stranou.
  Výklad Gemini bez citace neber.
- Opravy a upřesnění od vydavatele (errata, FAQ) jsou jiný dokument: přidej ho
  jako další soubor a řekni, že má před pravidly přednost.
- Překlad celého textu sem nepatří (výstup stejně dlouhý jako vstup, viz
  „Nedeleguj“ v `SKILL.md`).

## Když Gemini selže

Filtr, limit, prázdná odpověď: neprošlé úseky dodělej sám a past zapiš člověku do
`~/.claude/CLAUDE.md` (sekce Deleguj AI, řádek Pasti).
