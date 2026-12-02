# Marketplace: skilly z GitHubu do appky bez zipů

Marketplace je repo na GitHubu, které appka zná a ze kterého si bere skilly.
Člověk ho přidá jednou, pak u každého skillu klikne „Add“ a nové verze chodí
z GitHubu. Claude to za člověka naklikat nemůže: provede ho krok za krokem.

Názvy tlačítek odpovídají stavu z prosince 2026. Když člověk vidí něco jiného,
zeptej se, co na obrazovce je.

## Přidání marketplace (dělá člověk)

**Přidává se zvlášť na webu a zvlášť v desktopové appce.** Co se přidá v desktopu
tlačítkem „Add to this computer“, platí jen pro ten počítač; web a mobil o tom
nevědí. Začni webem.

### Web (claude.ai)

1. „Otevři claude.ai a v levém menu klikni na **Plugins**.“ (Ve starším rozhraní
   **Customize → Plugins**.)
2. „Vpravo nahoře klikni na **Add** a vyber **Add marketplace**.“
3. „Do pole napiš adresu repa ve tvaru `vlastník/název`, třeba
   `bavolna/jumpstart-by-bara`.“ Pod polem se ukáže „Will add https://github.com/…“.
4. „Zapni přepínač **Sync automatically**“ (drží pluginy aktuální, když se repo
   na GitHubu změní) „a potvrď tlačítkem **Sync**.“
5. „Otevře se seznam pluginů. **U každého skillu, který chceš, klikni na Add.**“
   Bez toho skill neběží.
6. „Otevři novou konverzaci a vyzkoušej ho.“

### Desktopová appka

1. „V Claude appce otevři **Plugins** (nebo **Customize → Plugins**).“
2. „Klikni na **Add** → **Add marketplace** a zadej stejnou adresu repa jako na webu.“
3. „U každého skillu klikni na **Add to this computer**.“
4. „Otevři novou konverzaci.“

### Soukromé repo

U soukromého repa (třeba vlastní `<jméno>-claude-skills`) appka při přidání
požádá o připojení GitHubu. Člověk ho připojí a povolí **Claude GitHub App**
přístup k tomu repu. Veřejné repo by to podle dokumentace potřebovat nemělo;
když se appka přesto zeptá, ať GitHub připojí.

## Nová verze

- **Web:** se zapnutým Sync automatically by měla dorazit sama. Jak rychle,
  zatím ověřené není. Čerstvě přidaný plugin má vždy nejnovější verzi.
- **Desktop:** sám se zatím aktualizovat neviděl. Člověk otevře **Plugins**, u
  marketplace menu (tři tečky) a klikne **Check for updates**.
- Novou verzi uvidí až **nová** konverzace.

## Jak se skill volá

Stačí napsat obyčejnou větu, která sedí na popis skillu („ulož skill“,
„zkontroluj skill“), a appka ho načte sama. Plné jméno skillu z marketplace je
`plugin:skill`, u jednoho skillu v pluginu se jmenují stejně, třeba
`skill-publishing:skill-publishing`.

## Vlastní repo jako marketplace

Aby šlo repo člověka přidat jako marketplace, potřebuje v kořeni soubor
`.claude-plugin/marketplace.json`. Jeden plugin = jeden skill, nic se nestěhuje:

```json
{
  "name": "<jméno>-skilly",
  "owner": { "name": "<jméno>" },
  "metadata": { "description": "Moje skilly pro Clauda." },
  "plugins": [
    {
      "name": "<název skillu>",
      "description": "<krátce, k čemu je>",
      "source": "./skills/<název skillu>",
      "strict": false,
      "skills": ["./"]
    }
  ]
}
```

- `name` marketplace: malá písmena, číslice a pomlčky, bez diakritiky.
- `name` pluginu = název složky skillu. Pak se skill volá `<název>:<název>`.
- Nový skill = nová položka v `plugins`. Co v seznamu není, appka nevidí.
- Soubor ulož do repa spolu se skillem (SKILL.md, sekce 5, krok 6) a ověř, že
  je to platný JSON (`node -e "JSON.parse(require('fs').readFileSync('.claude-plugin/marketplace.json','utf8'))"`).
- Když má člověk Claude Code s příkazem `claude`, ověří soubor i
  `claude plugin validate .` v kořeni repa.

Pak člověka proveď přidáním (část „Přidání marketplace“ výš) s adresou jeho repa.

## Když se skill neukáže

| Co se stalo | Co s tím |
|---|---|
| marketplace je přidaný, skill nikde | u pluginu se nekliklo **Add** (web) nebo **Add to this computer** (desktop); jinak pusť kontrolu SKILL.md (SKILL.md, sekce 2) |
| na webu je, v desktopu ne (nebo naopak) | přidává se zvlášť na obou místech |
| je tam stará verze | nová konverzace; v desktopu **Check for updates**; ověř, že je verze opravdu na GitHubu v `main` |
| appka hlásí chybu u marketplace | zkontroluj `marketplace.json` (platný JSON, `source` míří na existující složku se `SKILL.md`) a přesné znění chyby ukaž |
| stejný skill je v appce i nahraný zipem | co pak appka udělá, ověřené není. Nahranou verzi v appce smaž, až skill z marketplace funguje |
