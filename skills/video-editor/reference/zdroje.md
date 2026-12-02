# Odkud vzít záběry

Ať je zdroj jakýkoli, výsledek je stejný: **soubory v nové prázdné složce**
(`<úkol>\zdroj\`) a velikost ověřená proti zdroji. Kudy se na kterou službu chodí,
rozhoduje skill `nastroje`; tady jsou jen zkušenosti s videem. Zkušenost s novým
zdrojem zapiš člověku do Nastavení (řádek Odkud chodí záběry).

## Soubor v chatu nebo na disku

- Video poslané do chatu leží ve složce příloh session, cestu uvádí zpráva.
  Zkopíruj ho do `zdroj\`. Velká videa chatem neprojdou, pak jiná cesta.
- Na disku: člověk dá cestu. Jiné složky nelistuj bez zeptání, originály
  nepřesouvej ani nepřejmenovávej, jen kopíruj.

## Telefon

Nejjednodušší cesty z telefonu do počítače: nahrát na cloudový disk (Google
Disk, iCloud, OneDrive) a stáhnout odtud, nebo kabelem. **Posílání přes chatovací
aplikace video zmenší** (viz WhatsApp níž). U iPhonu ať člověk posílá originál
(„Zachovat originály“ / „Skutečná velikost“), ne zmenšenou kopii.

## Google Disk

- **Konektor Google Drive v appce:** vypiš složku, stáhni soubory. Hodí se na
  menší soubory; u videa nad pár set MB ověř, že se stáhlo celé.
- **Composio** (když je napojené a konektor nestačí):
  1. výpis složky `GOOGLEDRIVE_FIND_FILE` s `folder_id` a `fields`
     (`files(id,name,mimeType,size,md5Checksum)`);
  2. ke každému souboru `GOOGLEDRIVE_DOWNLOAD_FILE` vrátí dočasný odkaz ke stažení
     (`s3url`, platí asi hodinu);
  3. stáhnout `curl.exe -s -L -o <cíl> "<odkaz>"` a porovnat velikost na bajt se
     `size` z výpisu.
  Názvy nástrojů Composia se mění, ověř si je jeho vyhledáváním.
- **Google Disk pro počítač** (disk `G:`), má-li ho člověk nainstalovaný: soubory
  jen **zkopíruj** do `zdroj\` a pracuj s kopií. Na synchronizovaném disku nestříhej.
- Soubor, který vlastní cizí účet, může stažení odmítnout (403). Pak si ho člověk
  zkopíruje k sobě, nebo ho stáhne ručně.

## WhatsApp

WhatsApp Web v Chromu, přihlašuje člověk QR kódem. Otevírej jen chaty, které
člověk určí. Hlavička chatu → Média → video → ikona stažení (stažení souboru =
se souhlasem člověka). **WhatsApp videa zmenší** (běžně na 480 × 854), na
1080 × 1920 budou měkká: na ostrý reel chtěj originál jinou cestou.

## Google Fotky

Cizí knihovnu přes API číst nejde, zbývá prohlížeč. Postup **neověřený**: album
otevřít v Chromu, přihlášený účet ověřit, stáhnout videa jednotlivě (Shift+D)
nebo celé album jako zip. Po prvním ostrém použití zapiš, co fungovalo, člověku do Nastavení (řádek
Odkud chodí záběry) a řekni mu, ať dá vědět autorce.

## YouTube, Vimeo a jiné weby

Tenhle skill videa z webu nestahuje. Vlastní video si člověk stáhne ze svého
účtu (YouTube Studio, Vimeo → Stáhnout) a dá ti soubor. Cizí videa bez svolení
autora nestříhej.

## Po stažení

- `nastaveni.py` ukáže cestu k `ffprobe`; zjisti délku, rozlišení, otočení a HDR:
  `<ffprobe> -v error -select_streams v:0 -show_entries format=duration:stream=width,height,color_transfer:stream_side_data=rotation <video>`.
- Video z telefonu natočené na výšku bývá uložené jako 1920 × 1080 s otočením −90
  (nebo 90): ffmpeg ho sám postaví na výšku, výřezy (`vyrez`) se počítají až po
  tomhle otočení, tedy tak, jak video ukáže arch.
- Fotky s otočením v EXIF otočí taky. HEIC z iPhonu nejdřív převeď na JPG
  (`<ffmpeg> -i foto.heic foto.jpg`; přímo neověřené, výsledek si prohlédni).
- HDR (`arib-std-b67`, `smpte2084`; novější iPhony a některé Androidy) převede
  `strih.py` na běžné barvy sám.
