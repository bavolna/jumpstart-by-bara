# Recept: reels z dlouhého videa

Dlouhé mluvené video (přednáška, webinář, rozhovor) → dávka krátkých videí 9:16
s titulky, k třídění. Potřebuje whisper a YuNet (`instalace.md`, kroky 4–6).

`PY` = python z venv nástrojů, `S` = složka `scripts` tohoto skillu. Cesty piš
absolutně, v Bash nástroji v uvozovkách. Formát `spec.json` je v hlavičce
`reel.py`, formát `davka.json` v hlavičce `davka.py`.

## 1. Zdroj

- Potřebuješ kameru na řečníka. Sdílená obrazovka se slajdy a malým okénkem
  kamery se na 9:16 nehodí, řekni to hned.
- Zjisti rozlišení: `<ffprobe> -v error -select_streams v -show_entries stream=width,height <video>`
  (cesty k ffprobe a ffmpeg vypíše `nastaveni.py`; v PATH být nemusí).
  1080p a víc = výřez 9:16 podle obličeje. **Záznam na šířku pod 1080p** (720p)
  by byl ve výřezu zvětšený 2,7×, proto build sám zvolí rozložení `ctverec`
  (`ctverec.py`): řečník ve čtverci 1,5× uprostřed, za ním rozmazaný tentýž záběr,
  háček nad čtvercem, titulky pod bradou. Každá část má vlastní výřez; oči na
  spojích částí dorovná vodorovně (`"zarovnat_x": false` ve specu to vypne).
  Rozložení jde vnutit klíčem `"rozlozeni": "vyska"` nebo `"ctverec"`.
- **HDR.** Zjisti `color_transfer` (`zdroje.md`, „Po stažení“). `arib-std-b67` nebo
  `smpte2084` (novější telefony) = HDR; `reel.py` ho nepřevádí a reel by vyšel
  vybledlý. Zdroj nejdřív převeď na běžné barvy a dál pracuj s kopií (příkaz je
  sestavený z filtru ve `strih.py`, na mluveném videu **neověřený**: výsledek si
  prohlédni na snímku):
  `PY S\nastaveni.py <ffmpeg> -y -i <video> -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 16 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy <úkol>\prace\<video>_sdr.mp4`
- Pracovní složku založ mimo zdroj: `<úkol>\prace\` a `<úkol>\vystup\`
  (`<úkol>` = `<pracovní složka>\<název úkolu>`).
- Má-li záznam víc dílů, projdi všechny. Zeptej se, jestli nějaký ještě nechybí.
- **Jazyk a slova.** Přepis počítá s jazykem z `whisper_jazyk` ve stylu (sekce Styl v SKILL.md)
  (výchozí čeština). Jména a odborná slova, která v záznamu zazní, si od člověka
  vyžádej předem: jdou do `--prompt`, a když se opakují v každém videu, do
  `whisper_prompt` ve stylu.

## 2. Minutáž

- Máš podrobný přepis s časy (titulky VTT, minutáž po větách)? Stačí zvuk:
  `PY S\prepis.py <video> <úkol>\prace --jen-zvuk`.
- Jinak udělej celou minutáž: `PY S\prepis.py <video> <úkol>\prace --prompt "jména a slova navíc"`
  (na pozadí; s kartou NVIDIA hodina záznamu zhruba 20–25 min, na procesoru
  násobně déle, řekni to předem). Vznikne `.minutaz.txt`, `.wav` a `.words.json`.

## 3. Výběr momentů

Minutáž projdou **pomocníci** (nástroj Agent) po kusech, zhruba 30–40 min záznamu
na jednoho. Každý dostane kritéria ze SKILL.md (sekce „Co je dobrý reel“), k čemu
mají videa sloužit, a co už je vybrané z dřívějška. Vrátí kandidáty:

```
název (jen písmena bez diakritiky, číslice, _) | typ (např. reklama / organický) | od–do (čas minutáže)
| první slova | poslední slova | návrh háčku [myšlenka, pointa] | proč | riziko kontextu
```

Vyber sám nejlepší, sluč duplicity. Klip může mít víc částí (silná věta z konce
dopředu, závěr odjinud), ale všechny z **jednoho souboru** (spec má jeden `src`).
Závěr z jiného dílu = nejdřív oba úseky (s rezervou pár sekund) slepit:

```
PY S\nastaveni.py <ffmpeg> -y -ss A1 -to B1 -i dil1.mp4 -ss A2 -to B2 -i dil2.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 16 -c:a aac -b:a 256k slepene.mp4
```

(díly musí mít stejné rozlišení a formát zvuku), pak `prepis.py slepene.mp4 <vlastní složka>`
se stejným `--prompt` a vlastní dávka s tímhle `src`, `wav` a `work`.
Části z jednoho `src` v obráceném pořadí build zvládne (ověřeno u částí asi 1 min
od sebe); čím dál od sebe, tím pomaleji a víc paměti. Ptá-li se člověk na objem:
raději 10 dobrých než 30 průměrných, ale „vytěžit naplno“ znamená projít celé video.

## 4. Dávka a hranice

Sestav `davka.json` (cesty absolutní, `work` vlastní složka pro každý díl, do
`"prompt"` stejná slova navíc jako u minutáže) a pusť `PY S\davka.py davka.json`.
Spec, který už existuje, přeskočí. Každé `POZOR` dořeš podle `reference/pasti.md`
(„Hranice střihu“) a oprav čas ve specu. `PY S\segs.py spec.json` ukáže, co
z části zůstane po zkrácení pauz.

**Hranice ověřuj zvukem, ne časem z přepisu** (proč, viz `pasti.md`).
`PY S\hranice.py spec.json` (build ji pouští sám) projde začátek a konec každé části:
`POZOR` = hranice neleží v pauze aspoň 0,18 s: buď řečník navazuje (spoj je
v pořádku), nebo je střih uvnitř slova. Přepis to nerozhodne, rozhodne profil
z výpisu (po buildu i v `<name>.hranice.txt`), jemněji
`PY S\energie.py <video> od do 10` (hlasitost a ZCR po 10 ms): hlasité úseky
s nízkým ZCR jsou slabiky. U začátku spočítej slabiky mezi hranicí a prvním slovem
části (má být nula), u konce slabiky posledního slova do hranice (mají sedět
s přepisem). Nesedí-li, posuň hranici do nejbližší pauzy aspoň 0,18 s; když pauza
není, do propadu hlasitosti mezi slovy. Ověřenou hranici zapiš do `POZNÁMKY.md`
a dokud se její `parts` nezmění, znovu ji neřeš.

## 5. Titulky bez videa

`PY S\build_vse.py <specy této dávky> --jen-titulky` na pozadí (celou složku jen,
když v ní není starší dávka; ta by se přestavěla). Vznikne jen
`<name>.titulky.json` z přepisu sestříhaného zvuku, video ne:
**korektura titulků patří před render.**

## 6. Korektura titulků

Pomocník (jeden na 10–15 klipů) dostane výpisy `PY S\tit.py <vystup>\<name>.titulky.json`
a k nim přepis ze zdroje. Vrátí:

- `<name>_opravy.txt` s řádky `N=správný text` (UTF-8, vedle specu),
- hranice: začíná a končí klip celou větou? Není tam zbytek předchozí věty?
- kontext: co bez znalosti celého záznamu nedává smysl, nejistá slova k poslechu.

Klipy, kterým posouváš střih: postup „Posun střihu“ v `upravy-reelu.md`.

## 7. Build

`PY S\build_vse.py <specy této dávky>` na pozadí. Opravy z `_opravy.txt` použije
sám, pak u každého reelu:

1. **Přesné časy titulků** (`casy.py`, vždy): zapíše je do `titulky.json` (text
   ani čísla řádků nemění). Řádek kratší než 0,35 s se ve videu sloučí se
   sousedem, nikdy přes konec věty. Hlášení `<name>.casy.txt` (`!` = řádek se
   posunul o víc než 0,25 s proti dřívějšímu času).
2. **Hranice částí zvukem** (`hranice.py`): `<name>.hranice.txt`, spoje `<name>.spoje.json`.
3. Kontrola zvukových paketů (krok 0,0213 s).

Pod každým reelem vypíše `POZOR`: hranice k ověření, řádek kratší než 0,15 s,
který nejde sloučit, málo spárovaných slov (projdi `casy.py` z kroku 8),
u rozložení `ctverec` oči, které se v části posouvají nebo se na spoji nenašly.
Každé dořeš.

## 8. Kontrola, náhledy a třídění

Před odevzdáním: každé `POZOR` z buildu vyřešené;
`PY S\casy.py <vystup>\<name>.mp4 <vystup>\<name>.titulky.json [od do]` ukáže úseky
řeči vedle řádků (řádek nesmí začínat před řečí; ke konci reelu tolerance 0,15 s);
u rozložení `ctverec` hlídej skok očí na spojích částí (`skok_oci_px` ve `spoje.json`).

`nahled.py` dělá mobilní náhledy 720 × 1280 a kontroluje zvukové pakety
(`--kontrola` = jen kontrola):

```
PY S\nahled.py <vystup>\01_uvod.mp4 <vystup>\02_x.mp4 --do "<vystup>\k roztřídění" --jmeno "reklama – "
```

(víc videí najednou, jedno volání na předponu). Podsložky ve `vystup\` drží **jen
mobilní náhledy**: nové kusy do `k roztřídění` s předponou návrhu, člověk si je
pak rozhází do vlastních složek. Přepis každého reelu:
`PY S\tit.py <vystup>\<name>.titulky.json --text <vystup>\prepisy\<name>.txt`
(pro dávku krátký `.py` se smyčkou).

## 9. Poznámky a předání

Do `vystup\POZNÁMKY.md` tabulku: video | návrh použití | jedna věta, kde může
drhnout. Pod ni slova k poslechu a co jsi vynechal a proč.

Člověku napiš: kolik videí a kde, rozpad podle návrhu, nejdůležitější rizika, co
si poslechnout. Ptá-li se na nejlepší, vyber **jen pár skutečně silných** do
podsložky (např. `kandidáti`) a ke každému jednu větu proč.
