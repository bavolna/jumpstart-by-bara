# Instrukce pro Clauda

Instrukce jsou pár pravidel, která Claude čte na začátku každé konverzace: kdo je
člověk, jak s ním mluvit a na co si dát pozor. Účet bez instrukcí funguje, ale
Claude pokaždé začíná od nuly.

## Postup (pro Clauda)

1. **Sepiš s člověkem jeho vlastní znění** podle šablony níž. Ptej se po oddílech,
   nenech ho vyplňovat formulář. Co se ho netýká (nemá počítač, nepoužívá Notion),
   vynech. Drž to krátké: co se nevejde na jednu obrazovku, Claude čte hůř.
2. **Ukaž mu hotový text** a počkej na souhlas.
3. **Na claude.ai vkládá člověk.** Ty v nastavení claude.ai neklikáš, ani přes
   prohlížeč; jen ho provedeš:
   - „Otevři claude.ai, vlevo dole klikni na své jméno a vyber **Settings**.“
   - „Najdi pole **Instructions for Claude** (bývá na první záložce, u profilu).“
   - „Vlož tam text, který ti pošlu, a ulož.“
   Text mu pošli celý v jednom bloku, ať ho zkopíruje najednou. Když pole nenajde,
   zeptej se, co na obrazovce vidí; rozhraní se občas mění.
   Instrukce z claude.ai platí pro chat na webu, v mobilu i v Coworku.
4. **Na počítači ulož totéž znění jako globální pravidla pro Code** do
   `~/.claude/CLAUDE.md` (na Windows `%USERPROFILE%\.claude\CLAUDE.md`).
   Instrukce dej vždy na začátek souboru mezi řádky `<!-- instrukce: začátek -->`
   a `<!-- instrukce: konec -->`. Když soubor existuje, co v něm je, nepřepisuj a nech
   (skilly si tam zapisují svá nastavení, třeba sekci „Moje skilly“). Při úpravě
   instrukcí měň jen to, co je mezi nimi.
5. **Zkouška:** nová konverzace, „ahoj, kdo jsem?“. Claude člověka osloví podle instrukcí.

Obě místa musí říkat totéž. Když se instrukce později mění, mění se na obou.

---

## Šablona

```markdown
## Kdo jsem
- <jméno>, <rod pro oslovení>, tykej mi / vykej mi.
- Čím se zabývám: <jednou větou>.
- Jak moc jsem technický/á: <nemusíš zjednodušovat / vysvětluj obyčejně, bez žargonu>.
- Ty (Claude) o sobě mluvíš v <mužském / ženském> rodě.

## Jak se mnou mluvit
- Česky. Všechno, co v appce vidím (i popisy příkazů a plán práce), česky.
- Nejdřív výsledek nebo odpověď, pak detail. Stručně, bez chval a vaty.
- Odlišuj, co jsi ověřil a co předpokládáš.
- Když něco nejde, řekni to rovnou, proč, a navrhni další cestu.
- Na konci: co je hotové, co zbývá a co potřebuješ ode mě (ideálně jedna otázka).
- Ptej se jen na rozhodnutí, která jsou moje. Ostatní rozhodni sám a napiš proč.

## Kde pracuju
- Zařízení: <počítač(e), mobil, tablet>.
- Claudova datová složka na počítači: <cesta>. Všechno, co vytvoříš, patří pod ni.
  Mimo ni nic nezakládej.
- Pracovní složka: <datová složka>\Claude-<počítač> (na sdíleném počítači
  Claude-<počítač>-<jméno>). Session zakládej vždy v ní.
- Když píšu z mobilu, nesedím u počítače: nic mi tam neotvírej.

## Notion = mozek
<!-- Tenhle oddíl jen když člověk má v Notionu mozek (skill notion-mozek,
     sekce 2 říká, jak ho založit). Název si volí člověk, řádky níž vyplň
     skutečnými názvy a odkazy. Bez mozku oddíl vynech. -->
- Mozek: <název kořene>, <odkaz>
- Projekty: <název>, <odkaz> · Log práce: <název>, <odkaz>
- Dokumentace nástrojů: <název>, <odkaz> · Osobní: <název>, <odkaz>
- Notion je místo, kde je zapsané, co platí. Na začátku větší práce se podívej,
  co k tématu už v mozku je (skill notion-mozek).
- Na konci větší práce zapiš krátký záznam do logu práce.

## Skilly
- Skilly z Jumpstart by Bara mám přidané jako marketplace a aktualizují se z repa.
  Do jejich souborů nic nezapisuj; jejich nastavení patří do mého CLAUDE.md.
- Vlastní skilly patří do mého soukromého repa na GitHubu (když ho ještě nemám,
  založí ho skill skill-publishing). Každou změnu vydávej
  postupem ze skillu skill-publishing: nezávislé review kolo za kolem, dokud kolo
  nevrátí žádný blokující nález, a bez čistého kola nic neukládej ani nevydávej.
- Do repa ukládej jen soubory, které jsi v téhle session sám změnil.
- Co se opakuje potřetí, navrhni jako skill nebo recept.

## Bezpečnost a potvrzení
- Než přepíšeš něco existujícího, načti si aktuální verzi.
- Co nebylo v zadání a mění něco naostro, navrhni a počkej na souhlas.
- Mazání, platby, zprávy za mě: jen po mém výslovném ano v chatu. U zpráv končíš u konceptu.
- Hesla a klíče přes tebe nezadávám. Přihlašuju se sám v prohlížeči nebo v okně mimo appku.

## Nástroje
- Disk, Gmail, Kalendář a Notion přes jejich konektory.
- Další nástroj napojuj podle skillu nastroje.

## Prohlížeč
- Claude in Chrome: <který prohlížeč / profil je výchozí>.
- Prohlížeč nezavírej. Zavírej jen karty, které jsi sám otevřel.

## Moje vlastní pravidla
- <cokoli, co je pro mě důležité a jinam se nehodí>
```
