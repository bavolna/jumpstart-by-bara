# Codex (OpenAI), volitelný pomocník

Jen když má člověk **vlastní** účet ChatGPT s přístupem ke Codexu a chce ho
používat. Bez toho tenhle soubor přeskoč, na všechno v tomhle skillu stačí Gemini.

## Co to je

Codex CLI od OpenAI (příkaz `codex`, balíček npm `@openai/codex`). Hodí se na
druhý názor na text nebo kód a umí generovat obrázky.

- Instalaci a přihlášení tenhle skill neověřil na cizím počítači: postup ověř
  v oficiální dokumentaci OpenAI a přes `codex --help`. Přihlašuje se člověk,
  v prohlížeči nebo v samostatném okně PowerShellu mimo appku.
- Konverzace z příkazové řádky se ukládají jen na počítači (`~/.codex/sessions/`).
- Když je účet sdílený (firemní, rodinný), platí pravidlo ze `SKILL.md`: jen
  texty, které smí vidět majitel účtu, a šetři jeho limit.
- Konektory do Codexu nepřidávej a nic neměň v nastavení ChatGPT na webu.

## Jak volat

Text, jen čtení, bez zápisu:

```powershell
codex exec --skip-git-repo-check --sandbox read-only "zadání"
```

Spouštěj ve vlastní prázdné složce (`<pracovní složka>\temp\codex-prace\<úloha>\`)
s jen tím, co má Codex vidět. Sandbox `read-only` brání zápisu, ne čtení jinde
na disku, proto v zadání neodkazuj na jiné soubory. Odpověď je na konci
výstupu, před ní hlavička a `tokens used`.

## Obrázky

Codex umí generovat obrázky. Hotový obrázek uloží do
`~/.codex/generated_images/<id>/…png` a cestu vypíše na konci; do pracovní
složky ho v sandboxu nezapíše, zkopíruj ho sám.

```powershell
codex exec --skip-git-repo-check --sandbox workspace-write "Vygeneruj obrázek: … Na konci napiš jen cestu k souboru."
```

- V zadání: motiv, styl, barvy, formát (čtverec / 9:16 / 16:9), co na obrázku
  nesmí být. Referenční obrázek přidáš přes `-i soubor.png`, úpravu jako nové
  volání s původním obrázkem v `-i`.
- **Jen ilustrace, pozadí a motivy bez skutečných lidí.** Fotku ani podobu
  skutečného člověka sem neposílej.
- Obrázek si prohlédni (Read), než ho dáš dál.
