# Hudba pod video

Skill **žádnou hudbu neobsahuje** a sám žádnou nevybírá bez člověka. Hudba je
skoro vždy něčí dílo: do videa smí jen ta, kterou člověk smí použít tam, kam
video půjde. Když si licencí nejsi jistý, řekni to a hudbu nevkládej.

## Kde ji vzít

| Cesta | Kdy | Pozor |
|---|---|---|
| **Hudební knihovna sítě** (Instagram, TikTok, YouTube) při nahrávání | nejjistější, licenci řeší síť | video se odevzdává **bez zvuku**; člověku připrav 3–4 tipy (nálada, žánr, tempo), skladbu si vybere a poslechne sám |
| **Knihovna volné hudby od provozovatele sítě** (Meta Sound Collection pro Instagram a Facebook, Audio Library na YouTube) | když má být hudba už ve videu a půjde na tu síť | podmínky odsouhlasí člověk svým účtem; platí jen pro sítě toho provozovatele |
| **Vlastní nebo koupená hudba** | člověk má licenci (vlastní skladba, předplatné hudební banky) | soubor dodá on; zeptej se, na co se licence vztahuje |
| **Volné dílo (public domain, CC0)** | když chce hotové video s hudbou a nic z výš uvedeného | volná musí být **skladba i nahrávka**; viz níž |

Poslechnout si hudbu neumíš. Vybíráš podle názvu, žánru, nálady a tempa
a člověku to řekni, ať si tipy přehraje sám.

**Volné nahrávky** (Wikimedia Commons, Musopen): licenci ověř na stránce
konkrétního souboru (`PD-US-record-expired`, `Public Domain Mark`, CC0), ne podle
kategorie. `PD-US-record-expired` znamená volnou nahrávku **jen v USA**; jinde
(i v Česku a EU) může být nahrávka nebo skladba ještě chráněná, stav v zemi
člověka a v zemích, kam video míří, se ověřuje zvlášť. Nejde-li to ověřit,
nahrávku nepoužívej. Stažení souboru = zeptat se předem (název, zdroj, velikost); soubor
do vlastní nové složky (`<úkol>\hudba\`). Do popisku videa přidej řádek
`🎵 Autor – Skladba`.

**I volnou nahrávku může Instagram nebo Facebook označit jako chráněnou**
(automatické rozpoznávání hudby velkých vydavatelství). Video se pak v některých
zemích ztlumí a ztratí dosah; stalo se to u volné nahrávky klasické skladby.
Námitku může podat jen majitel účtu. Pro Instagram a Facebook je proto jistější
knihovna sítě.

Náladu vyber podle obsahu: stará nebo historická věc = ragtime či klavír z přelomu
století; klidná příroda = pomalý klavír; svižný úvod sedí ke zrychleným pasážím.

## Jak ji dát pod video

`strih.py` s blokem `"hudba"` (formát v hlavičce skriptu). Předtím zjisti, kde
dozní poslední tón:

```
<ffmpeg> -i skladba.ogg -af silencedetect=n=-45dB:d=0.4 -f null -
```

`"konec"` = `silence_start` ticha, které trvá až do konce souboru; žádné takové
není → `"konec"` vynech. Když se délka skladby od videa liší nejvýš o 6 %, skript
ji zrychlí nebo zpomalí tak, aby poslední akord dozněl na posledním záběru. Jinak
ji ořízne se dvousekundovým dozněním; kratší skladbu odmítne.
Hlasitost −14 LUFS, jak ji používají sociální sítě (s původním zvukem jen přibližně).
