# Druhý názor na text

Na čtení zvenku: jiný model si všimne jiných věcí. Platí „Co do jiné AI nikdy
neposílat“ ze `SKILL.md`.

## Přes Gemini

1. Text ulož do `<pracovní složka pro Gemini>\<úloha>\text.md`.
2. Zadání do souboru: „Přečti soubor … (plná cesta) a … Vrať body, ne přepsaný
   text. U každého bodu ocituj místo, kterého se týká.“
3. Zavolej `scripts/gemini.ps1` s `-ZadaniSoubor`.

## Přes Codex (jen když je v Nastavení)

1. Text dej do prázdné složky `<pracovní složka>\temp\codex-prace\<úloha>\text.md`.
2. Ve stejné složce spusť:
   `codex exec --skip-git-repo-check --sandbox read-only "Přečti text.md a … Vrať body, ne přepsaný text."`

## Co s výsledkem

Body ber jako podněty, ne jako opravu. Ověř, že citované místo v textu opravdu
je a že výhrada sedí. Co z nich převzít, rozhoduješ ty, u textů člověka on.
