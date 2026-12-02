# Recept: styl titulků a háčku

Výchozí vzhled je v `config/styl.json` skillu, vlastní změny člověka
v `<nástroje>\styl.json` (jen změněné klíče, ve stejné struktuře; `config/styl.json`
ve skillu neměň). Ve skriptech není natvrdo nic:

- `titulky`: font, velikost, barva (`#RRGGBB`), barva a síla obrysu, stín, výška
  od spodu, boční okraj, barva právě mluveného slova, barva zvýrazněných slov,
  kolik znaků a slov na řádek, `velka_pismena`.
- `hook` (háček nahoře): font, velikost myšlenky a pointy, barva textu, barva
  a průhlednost pruhu pod ním, odsazení od vrchu a od krajů.
- `strih` a `vystup`: zkracování pauz, kolik nechat za posledním slovem
  (`konec_s`), rozměr, kvalita, hlasitost.
- `rozlozeni`: výchozí hodnoty podle rozložení, přes výchozí styl (`ctverec`:
  titulky pod bradou, háček nad čtvercem, delší konec). Spec je přepíše dál.
- `whisper_jazyk` (jazyk řeči, kód jako `cs`, `sk`, `en`) a `whisper_prompt`
  (slova a jména, která má přepis znát), oboje na nejvyšší úrovni.

Hodnoty ve skillu jsou neutrální výchozí (bílé písmo s černým obrysem, mluvené
slovo žlutě). Vlastní vzhled má odpovídat značce člověka: zeptej se na jeho barvy
a font, nebo je vezmi z jeho podkladů (design systém, web), a odlaď podle postupu níž.

Dvě výjimky z „změň a přestav“:

- `max_znaku`, `max_slov`, `whisper_jazyk` a `whisper_prompt` platí jen pro
  **nově generované** přepisy (titulky; `whisper_prompt` i minutáž, ta po smazání
  `<jméno>.json` z pracovní složky, a okna dávky po smazání složky `work`).
  Na hotovém reelu to znamená přepsat titulky = postup „Posun střihu“
  v `upravy-reelu.md` (titulky i `_opravy.txt` na `.stare`). Na zkoušku proto
  `titulky.json` nekopíruj a nech ho whisper vyrobit. `whisper_prompt` se skládá
  s `prompt` ze specu (ten nese jen slova navíc).
- Změna `strih` mění úseky střihu = jako posun střihu: časy titulků build dorovná
  sám, ale slova na krajích částí zkontroluj.

## Ladění s člověkem

1. Změnu zkus na jednom reelu přes `"styl"` ve **zkušební kopii** specu: jiné `name`
   a `out_dir` do `<pracovní složka>\temp\styl-zkouska\`, cesty absolutně. U čistě
   vzhledových změn (ne `max_*`, jazyk ani prompt) zkopíruj i titulky jako
   `<out_dir>\<nové name>.titulky.json`. Videa, která už člověk má, se tak nepřepíšou.
2. Ukaž snímek, ne celé video: `<ffmpeg> -v error -ss 3 -i <test>.mp4 -frames:v 1 <test>.png`
   (cestu k ffmpeg vypíše `nastaveni.py`) a pošli PNG, případně dva snímky
   vedle sebe (před a po). Snímek ber z místa, kde je vidět titulek i háček.
3. Až odsouhlasí, zapiš změněné hodnoty do `<nástroje>\styl.json` (soubor založ,
   když není; co v něm je, nepřepisuj) a v Nastavení uprav řádek Styl titulků.
   Platí hned, `nastaveni.py` ukáže, že vlastní styl našel.
4. Hotová videa se sama nezmění. Přestavět je (`build_vse.py`) jen na pokyn.

Zvýrazněné slovo má svou barvu i ve chvíli, kdy se vyslovuje (přednost před
barvou mluveného slova).

## Font

Font musí být v počítači nainstalovaný (titulky ho hledají v systému podle
názvu). Výchozí Segoe UI Black je součást Windows. Skill žádný font nepřibaluje
a sám žádný nestahuj: vlastní font (např. písmo značky) si člověk obstará
a nainstaluje sám a odpovídá za to, že ho smí ve videích použít. Po instalaci
ověř na snímku českou diakritiku (ř, ě, ů, ť). Když font nejde najít, titulky se
tiše vykreslí náhradním písmem, proto se na snímek vždy podívej.
