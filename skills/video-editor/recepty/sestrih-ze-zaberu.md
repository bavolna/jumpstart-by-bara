# Recept: sestřih ze záběrů bez mluvení

Záběry, ve kterých nikdo nemluví (unboxing, výlet, prostředí, výroba) → reel 9:16,
s hudbou nebo bez zvuku. Rytmus dělá střih: co se má ukázat, běží normálně, mezi
tím se zrychluje.

Parametry konkrétního formátu (co ukázat, v jakém pořadí, jak dlouhé, kam nahrát)
dává zadání člověka nebo recept v jeho vlastním skillu. Tenhle recept drží mechaniku.

`PY` = python z venv nástrojů, `S` = složka `scripts` tohoto skillu, `<ffmpeg>` =
cesta z výpisu `nastaveni.py`. `<cíl>` v příkazech je vždy **jiný soubor než vstup**
(`-y` přepíše starší cíl bez ptaní). Cesty piš absolutně, v Bash nástroji v uvozovkách.

## 1. Záběry

Podle `reference/zdroje.md` do `<úkol>\zdroj\`; pracovní soubory do `<úkol>\prace\`,
hotová videa do `<úkol>\vystup\` (`<úkol>` = `<pracovní složka>\<název úkolu bez diakritiky, s pomlčkami>`,
pracovní složka je v Nastavení).

Po stažení zjisti u každého videa délku, rozlišení, otočení a HDR (`zdroje.md`,
část „Po stažení“).

Mluví-li se ve videu, je to recept `reels-z-videa`. Nejsi si jistý a whisper je
nainstalovaný? `PY S\prepis.py <video> <úkol>\prace`: když minutáž opakuje pořád
stejnou větu (whisper si v tichu vymýšlí), nikdo nemluví. Bez whisperu se zeptej.

## 2. Prohlédnout záběry

`PY S\arch.py <video> <úkol>\prace\arch_cele.jpg 0-<konec>/4` a arch si prohlédni
(nástroj Read; dlouhé video rozděl po zhruba 2 min na víc archů). Zapiš si mapu:
co je kde (krabice 0:00–0:15, návod 0:27–0:46…). Pak archy po 1 s kolem kandidátů
a po 0,25–0,5 s tam, kde hledáš přesnou hranici.

**Momenty, kdy se věc drží v klidu (v dlani, na stole), najdeš jen očima.** Měření
pohybu nepomůže, ruce se hýbou pořád. Projdi všechno, co člověk ve videu ukazuje,
a každý takový moment zapiš, i když vypadá podobně jako jiný. Na vynechaný se
lidé ptají nejvíc.

Záběr uložený bokem nebo vzhůru nohama (telefon nad stolem to dělá) poznáš
z archu podle textu v obraze. Srovná ho `"otoceni"` u zdroje (krok 3).

## 3. Plán `strih.json`

Formát je v hlavičce `strih.py`: zdroje (videa, fotky, předělové obrázky) a úseky
v pořadí. Přečti si ji, než plán napíšeš. Výchozí rychlosti, dokud zadání neřekne jinak:

| Co | Rychlost |
|---|---|
| věc ukázaná v klidu (v dlani, otevření víka) | 1×, 1,5–3 s |
| prohlížení s detaily (karty, stránky, výhled) | 1,5–2,5× |
| běžná manipulace | 3–6× |
| hluché místo (rozbalování, fólie, hledání) | tak, aby úsek trval asi 1,2 s (zrychlení = délka / 1,2; 8–30×) |
| fotka | 2–3 s s přiblížením (`zoom` 0,04–0,07) |
| předělová obrazovka | 2–2,5 s |

Délku dává zadání. Když ji nedává, zeptej se, kam video půjde, a limit délky té
sítě si ověř (mění se). Kratší bývá lepší: většina diváků nedokouká, takže to
nejlepší patří na začátek. Ukázané momenty se kvůli délce nekrátí, radši zrychli
nebo vynech hluchá místa.

Plán ulož jako `<úkol>\strih.json` (relativní cesty v něm pak sedí jako v hlavičce
`strih.py`) a každou verzi si zkopíruj vedle (`strih_v1.json`…). Jméno výstupu
mezi verzemi neměň, řídí se jím cache úseků.

**Zvuk.** `"puvodni_zvuk": false` = video bez původního zvuku (šustění, hlasy
z okolí). S `true` zůstane zvuk jen u úseků do 2×, rychlejší jsou tiché.
Hudba viz krok 5.

**Přechody, stmívání, otočení** (zápis v hlavičce `strih.py`). Stříhá se natvrdo,
přechody jen na přání nebo podle receptu člověka:

- prolnutí 0,5 s (`{"prechod": "prolnuti"}` u úseku, na který se přechází) sedí
  tam, kde se mění druh záběru, třeba video → fotka;
- stmívání přes černou mezi úseky (`"prechod": "stmivani"`, 1–1,2 s) jako předěl
  mezi částmi;
- každý přechod reel zkrátí o svou délku;
- začátek z černé a konec do černé: `"stmivani": {"zacatek": 0.5, "konec": 1}`.
  U „dej tam stmívání“ se zeptej, jestli mezi úseky, nebo na kraje;
- `"otoceni"` (stupně, kladné po směru hodinových ručiček): násobky 90° beze
  ztráty; malý úhel srovná záběr natočený nakřivo a trochu ho přiblíží. Úhel
  odhadni z archu a po buildu zkontroluj. `"zrcadlo": true` obraz převrátí;
- `"vyrez"` se u otočení o 90° měří v ještě neotočeném obraze (hlavička `strih.py`).

**Fotky** dávej jako JPG nebo PNG. HEIC z iPhonu nejdřív převeď a výsledek si
prohlédni (`reference/zdroje.md`, „Po stažení“); přímo v plánu může vyjít špatně
otočená nebo jen její výřez, bez chyby.

**Předělová obrazovka nebo titulní text** je obyčejný obrázek 1080 × 1920 jako
zdroj (PNG, JPG). Vyrobí ho člověk, jeho šablona, nebo ho připravíš jiným
nástrojem; tenhle skill obrázky nekreslí.

## 4. Build a kontrola

`PY S\strih.py <úkol>\strih.json` na pozadí (2 min videa zhruba 3–4 min, na slabším
počítači déle). Při další verzi se přestaví jen změněné úseky. Pak:

1. ve výstupu musí být řádek `zvuk OK` a žádné `POZOR`;
2. arch z hotového videa kolem všeho, co se měnilo (`arch.py` na výstup), a přes
   celý reel po 2–4 s: sedí pořadí, není tam černý nebo zamrzlý snímek, otočení
   je správně;
3. délka z výpisu (`celkem … s`) odpovídá zadání.

`PY S\nahled.py <úkol>\vystup\<reel>.mp4` → `_mobil.mp4` (720 × 1280) pošli člověku
k prohlédnutí. Připomínky („tohle je moc rychlé“, „chybí ten dílek“) bývají s časy
z náhledu: dohledej je ve výpisu úseků a v arších a uprav úseky. Počítej se 2–3 koly.

## 5. Hudba

Nejdřív se zeptej (nebo se podívej do Nastavení), jestli hudbu člověk přidá sám
při nahrávání na síť, nebo ji chce mít ve videu. Podle toho `reference/hudba.md`.
Blok `"hudba"` ve `strih.json` se dorovná na délku videa při každém buildu, takže
ho můžeš přidat kdykoli.

## 6. Text nebo obrázek přes začátek videa

Průhledný PNG 1080 × 1920 (cedule, nadpis) položený přes první sekundy, na konci
se rozplyne. Tady na 3,6 s, mizí od 3,2 s; délku uprav podle záběru:

```
PY S\nastaveni.py <ffmpeg> -y -i reel.mp4 -loop 1 -t 3.6 -i text.png -filter_complex "[1:v]format=rgba,fade=t=out:st=3.2:d=0.4:alpha=1[t];[0:v][t]overlay=0:0:eof_action=pass,format=yuv420p[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 17 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart <cíl>
```

Zkontroluj archem prvních sekund, že text nezakrývá to hlavní v záběru. Jde to
spojit s odlehčením z kroku 7 do jednoho průchodu (`-crf 22 -preset slow -maxrate
12M -bufsize 24M`), ať se video nekóduje dvakrát.

## 7. Předání

Velkou MP4 pro sociální sítě odlehči (síť ji stejně překóduje):

```
PY S\nastaveni.py <ffmpeg> -y -i reel.mp4 -c:v libx264 -crf 22 -preset slow -maxrate 12M -bufsize 24M -c:a copy -movflags +faststart <cíl>
```

(2 min vyjdou zhruba na 120 MB.) **Bez zvukové stopy** (hudbu přidá člověk při
nahrávání): místo `-c:a copy` dej `-an`.

Odevzdej podle SKILL.md, „Složky a předávání“. Po nahrání na cloudový disk ověř,
že soubor dorazil celý: porovnej velikost, a kde to disk umí, i kontrolní součet
(`Get-FileHash -Algorithm MD5 <soubor>` proti `md5Checksum` z Google Disku).

## Úprava hotového reelu

Hotový reel s hudbou jde zkrátit i bez zdrojů, z ostré MP4. Obraz se stříhá, hudba
běží od začátku bez skoku a v nové délce se 2 s ztlumí. Příklad: vystřižení
20–40 s z reelu dlouhého 46,6 s (zbude 26,6 s):

```
PY S\nastaveni.py <ffmpeg> -y -i reel.mp4 -filter_complex "[0:v]split=2[a][b];[a]trim=0:20,setpts=PTS-STARTPTS[a1];[b]trim=start=40,setpts=PTS-STARTPTS[b1];[a1][b1]concat=n=2:v=1:a=0[v];[0:a]atrim=0:26.6,afade=t=out:st=24.6:d=2[z]" -map "[v]" -map "[z]" -c:v libx264 -crf 16 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart <cíl>
```

Čísla přepočítej: `atrim` = nová délka, `afade st` = nová délka − 2. U reelu bez
zvuku vynech celou část `[0:a]…[z]` i `-map "[z]"` a kodek zvuku. Pak odlehči
podle kroku 7.

## Víc reelů z jedné hromady záběrů

Nejdřív arch všech záběrů (po 4 s), z něj návrh rozdělení do reelů podle tématu
nebo nálady s jednou větou ke každému. Člověk vybere, pak má každý reel vlastní
`strih.json` a výstup.
