# Recept: úpravy hotového reelu s titulky

Pro reely z receptu `reels-z-videa`. Úpravy sestřihu bez mluvení (rychlost úseku,
přechod, zkrácení) jsou v `sestrih-ze-zaberu.md`.

`PY` = python z venv nástrojů, `S` = `scripts` tohoto skillu. `<specy>` = složka,
kde spec vyrobila dávka (tam leží i `_opravy.txt`); `<out>` = `out_dir` ze specu
(ostrá videa, `titulky.json`). Cesty piš absolutně, v Bash nástroji v uvozovkách.

Úprava na pokyn člověka je i pokyn obnovit náhled tam, kde ho má:
`nahled.py --do <složka>`, v `k roztřídění` s `--jmeno "<předpona> – "`,
v jeho roztříděných složkách bez předpony.

## Oprava titulku

1. `PY S\tit.py <out>\<name>.titulky.json` → číslo řádku. Nechtěné slovo z řádku
   vyhoď; celý řádek smazat nejde (prázdný text skript odmítne).
2. Do `<specy>\<name>_opravy.txt` připiš `N=nový text` (UTF-8; řádek se stejným N
   přepiš, nepřidávej druhý). Soubor si pamatuje všechny opravy, kdyby se build opakoval.
3. `PY S\oprav.py <out>\<name>.titulky.json <specy>\<name>_opravy.txt`, pak `PY S\reel.py build <spec>`.
4. Přečti `tit.py` znovu a ověř opravený řádek; přepis obnov `tit.py … --text <out>\prepisy\<name>.txt`.
5. Má-li reel verzi `_bez_hooku`, zkopíruj opravený `titulky.json` na
   `<name>_bez_hooku.titulky.json` a postav i ji.

## Posun střihu

1. Uprav čas v `parts` ve specu, u verze `_bez_hooku` stejně i v jejím specu.
   Hranici ověř `energie.py` / `kolem.py`; mimo okna dávky
   `slova.py <prace>\<jméno>.words.json od-do`, je-li celá minutáž z `prepis.py`
   (časy ±1 s, hranici pak ověř `energie.py` a `hranice.py spec.json`).
   Mění-li posun jen pauzu nebo zbytek slova, který v titulcích není, `titulky.json`
   nech: build časy dorovná podle nového zvuku sám, kroky 2–3 odpadnou a stačí
   postavit oba specy (`build_vse.py`). Při změně slov dál:
2. Přejmenuj `<name>.titulky.json` → `<name>.titulky.json.stare` a `<name>_opravy.txt`
   → `<name>_opravy.txt.stare` (totéž s `<name>_bez_hooku_opravy.txt`, existuje-li):
   titulky se musí přepsat z nového zvuku a čísla řádků se posunou.
3. `reel.py build` jen hlavního specu, pak **přečti všechny titulky** a opravy
   z `.stare` zapiš do nového `<name>_opravy.txt` s čísly řádků z nového `tit.py`,
   `oprav.py`, build. Ruční `"z": true` z `.stare` nastav znovu (po `oprav.py`).
   Místo ručních buildů jde pustit `build_vse.py` s oběma specy, ale až po kroku 4
   (jinak `_bez_hooku` se starými titulky).
4. Verzi `_bez_hooku` dej nový `titulky.json` (kopie) a postav ji taky.

## Verze bez háčku

Spec zkopíruj jako `<name>_bez_hooku.spec.json`, vyhoď `hook`, `name` doplň
o `_bez_hooku`, zkopíruj `<name>.titulky.json` na `<name>_bez_hooku.titulky.json`
(časy jsou stejné), build, náhled.

## Přejmenování

Nový název jen písmena bez diakritiky, číslice a `_` (jinak se rozbije filtr titulků).
Přejmenuj všechno najednou: spec (i `name` uvnitř), `_opravy.txt`, `.titulky.json`
(i `.stare`), `.mp4`, `_mobil.mp4`, `.ass`, přepis v `prepisy\`, náhledy
v podsložkách, a totéž u verze `_bez_hooku`. Uprav název v `davka.json`
a `POZNÁMKY.md`.

## Přesun náhledů mezi složkami

V podsložkách jsou jen mobilní náhledy. Přesouvej na pokyn člověka, předponu
návrhu (`reklama – `) při přesunu do jeho roztříděné složky vynech. Zapiš do
`POZNÁMKY.md`. Je-li složka otevřená v Průzkumníku, nejde smazat: řekni to, ať ji
člověk zavře nebo smaže sám.

## Zvýraznění slov

Do specu `"zvyraznit": ["klid", "klidu", "klidem"]`: po jednom slově, všechny
tvary, které chceš chytit (porovnává se celé slovo bez velikosti písmen
a interpunkce). Nebo u jednoho výskytu `"z": true` u slova v `titulky.json`,
až po opravách titulků (oprava řádku příznak ztratí nebo nechá na jiném slově).
Pak build. Barva je `zvyraznene_slovo_barva` ve stylu (sekce Styl v SKILL.md). Verze
`_bez_hooku` má vlastní spec i titulky: totéž do jejího specu, resp. znovu
zkopírovat titulky, a postavit obě.
