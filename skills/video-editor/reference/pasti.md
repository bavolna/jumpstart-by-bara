# Pasti při střihu

Každá z nich se reálně stala. Prahy hlasitosti jsou naměřené na jednom řečníkovi
a jedné místnosti: u každého nového řečníka je ověř.

## Sestřih ze záběrů

- **Jméno výstupu mezi verzemi neměň.** Cache úseků se řídí jménem výstupu; nové
  jméno = všechno se staví znovu. Starší verzi videa si zkopíruj stranou.
- Vložený nebo smazaný úsek přestaví i všechny úseky za ním. Změna rychlosti nebo
  času jednoho úseku přestaví jen ten.
- Konec úseku za koncem zdroje skript odmítne (jinak by vznikl zamrzlý obraz).
  Délku zdroje ber z `ffprobe`, ne z archu.
- Délky úseků, přechodů a stmívání se zaokrouhlují na desetiny sekundy. Krátké
  úseky (pod 0,5 s) s přechodem z obou stran nemusí vyjít: skript řekne, že je
  úsek na přechody krátký.
- `"vyrez"` u zdroje otočeného klíčem `"otoceni"` o 90° se měří v ještě neotočeném obraze; na prohlížení
  si udělej malou otočenou kopii a archy dělej z ní
  (`<ffmpeg> -y -i <video> -vf "transpose=clock,scale=-2:480" -an <prace>\otocene.mp4`;
  `clock` = o 90° po směru, `cclock` = proti směru), souřadnice výřezu ale měř
  v originálu.
- Původní zvuk zůstává jen u úseků do 2×. Rychlejší úseky a fotky jsou tiché,
  takže zvuk „skáče“. Buď celé bez původního zvuku, nebo s hudbou přes něj.
- Video z telefonu v HDR vypadá po prostém překódování vybledle. `strih.py` ho
  převádí sám; přímý `<ffmpeg>` z receptů (odlehčení, text přes úvod) pouštěj až
  na výstup `strih.py`, ne na surové HDR video.

## Titulky

- **Po každém novém vygenerování titulků přečti všechny řádky**, ne jen začátek
  a konec. Posun střihu se změnou slov = odložit `titulky.json` = whisper je
  přepíše znovu a staré opravy jsou pryč.
- Titulky jsou z přepisu **už sestříhaného zvuku**, ne z dlouhého záznamu.
  Časy slov z dlouhého přepisu ujíždějí až o 1 s, z přepisu celého reelu až o 3 s
  (titulky „hodně napřed“, slepený řádek s nulovou délkou se vůbec neukázal).
  Proto je build vždy přečasuje po oknech do 4 s (`casy.py`). Časy v `titulky.json`
  neposouvej o konstantu.
- Kontrola titulků přepisem po jednotlivých řádcích (okno pod 1 s) nefunguje,
  whisper si vymýšlí (typicky větu „Titulky vytvořil …“; takové okno `casy.py` zahodí). Okna 2–5 s bez promptu
  fungují, prompt umí slova přimyslet (`casy.py` prompt bere, přimyšlené slovo se
  s titulky prostě nespáruje).
- Whisper useknuté slovo „doplní“. Titulky proto **nejsou důkaz**, že střih
  slovo nesekl. Konec ověř přes `energie.py`, případně přepisem krátkých výřezů.
- Whisper kazí jména, cizí a odborná slova. Dej je do `prompt` ve specu nebo do
  `whisper_prompt` ve stylu.
- Když se řečník přeřekne (řekne opak toho, co myslí), titulek oprav na myšlený
  smysl a napiš to do poznámek. Gramatiku a styl řeči v titulcích neopravuj,
  dokud si o to člověk neřekne.

## Hranice střihu

- Časy z VTT a z přepisu dlouhého okna bývají zaokrouhlené na celé sekundy:
  část pak začne uprostřed slova nebo chytí konec předchozí věty. Proto `davka.py`
  hledá hranice podle prvních a posledních slov a `snap.py` je dorovná do pauz.
- `snap.py` vrátí **záporný konec**, když pauzu nenajde (řečník navazuje).
  `davka.py` pak dá dočasně +0,45 s a hlásí `POZOR`. Každé `POZOR` dořeš ručně:
  `kolem.py` (slova kolem času), `energie.py` (propad hlasitosti), případně
  přepis výřezů končících v různých propadech a vzít nejkratší celý.
- `POZOR slabá shoda` = slova z výběru se v okně nenašla dobře: ověř `kolem.py`,
  oprav první/poslední slova v `davka.json`, smaž jen `<name>.spec.json` toho klipu
  a pusť dávku znovu bez `--prepsat` (ten by přepsal specy všech klipů). Byl-li klip
  už postavený, dál jako „Posun střihu“ (`upravy-reelu.md`), jinak zůstanou staré titulky.
- Build stáhne hranici do ticha, které začíná nebo končí do 0,3 s od ní.
  Hranice ručně proto dávej do pauzy, ne těsně před krátké slovo („Jo.“) před
  pauzou, jinak ho build tiše uřízne a titulky to neukážou.
- Krátká ticha (pod 0,18 s) jsou souhlásky p/t/k uvnitř slova, ne pauza. Střih do
  nich nechá zbytek slova: reel začínal „-tranu“ („Na druhou s|tranu“, 30 ms
  ticha), jinde zůstalo „konkrét|“ (70 ms v „t“). Whisper u výřezu od kraje zbytek
  slova spolkne, takže přepis to neprozradí. Hranice proto ověřuj zvukem
  (`hranice.py`, `energie.py` po 10 ms se ZCR) a spoj přepisem úseku samotného.
- Konec v šumu místnosti (pozadí kolem −48 dB) `snap.py` nepozná.
- Tiché poznámky mimo téma (čtení chatu, „já nevím, jaký je kontext“) whisper
  v dlouhém přepisu vynechá, ale ve střihu zůstanou. Konec části dej do propadu
  pod −50 dB.
- **Prahy.** Řečník, na kterém se ladilo, ztišuje konce vět na −35 až −43 dB,
  skutečné ticho je pod −50 dB. Odtud: −44 dB = zkracování pauz ve střihu
  (`config/styl.json`, `strih`; při −32 dB polykal slova), −48 dB = pauza pro
  hranice v `snap.py` (natvrdo `TH`), −50 dB = ruční kontrola konce v `energie.py`.
  U jiného řečníka, mikrofonu nebo hlučnější místnosti je změř `energie.py` na
  několika koncích vět a `ticho_db` uprav v `<nástroje>\styl.json` (nebo ve specu přes `"styl"`), ne ve skillu.

## Zvuk

- `loudnorm` v dynamickém režimu vydá první asi 3 s se zmatenými časy paketů.
  Převod do wav to nepozná, přehrávače ale hrají šum a ticho (vypadá to jako
  chyba nahrání). `reel.py` i `strih.py` proto za loudnorm dávají
  `aresample=48000,asetpts=N/SR/TB`. `nahled.py`, `strih.py` a `build_vse.py` to
  kontrolují: kroky všech paketů musí být 0,0213 s.

## Windows a PowerShell

- .NET má jiný aktuální adresář než PowerShell → v `[IO.File]` a podobných
  používej **absolutní cesty** (relativní cesta jednou přepsala špatný spec).
- České uvozovky „ “ v argumentech se rozbijí → opravy titulků přes soubor
  `<name>_opravy.txt`.
- Python přímo v příkazu s f-stringy se v PowerShellu rozbije → piš `.py` soubor
  (do `<úkol>\prace\`).
- Přesměrování `>` zapisuje ve starším PowerShellu UTF-16 → výstup do souboru
  ať zapisuje skript (`tit.py --text`).
- Skripty přepínají výstup na UTF-8, aby se diakritika v Bash nástroji nerozbila.
- Každý `--prompt` pro whisper jde přes `prompt_arg` z `nastaveni.py`, jinak do
  něj diakritika dorazí rozbitá a nic to neohlásí. Skripty to dělají samy; týká
  se to jen whisperu spouštěného ručně.
- JSON piš nástrojem Write, ne přes `echo` (diakritika, uvozovky, kódování).

## Čas a spotřeba

Orientačně, na starším herním notebooku se slabší kartou NVIDIA; na procesoru
je přepis násobně pomalejší, střih podobný.

- Sestřih ze záběrů: 2 min videa zhruba 3–4 min, další verze jen změněné úseky.
- Minutáž whisperem: hodina záznamu zhruba 20–25 min.
- Build reelu s titulky 1–4 min: render 40s reelu asi 30 s, přesné časy titulků
  asi 3 s whisperu na 1 s reelu. Verze bez háčku vezme okna z cache.
- Dávka 37 klipů včetně oken whisperu zhruba 2 h strojového času → na pozadí.
- Skripty běží s nižší prioritou, aby počítač při střihu zůstal použitelný. Na
  zaplněnou paměť to vliv nemá: když je počítač pomalý, ať člověk zavře, co nepotřebuje.
- Korekturu titulků a průchod minutáží dělej pomocníky (nástroj Agent), ať se
  hlavní session nezahltí.
