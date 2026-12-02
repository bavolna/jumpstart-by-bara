# Rešerše na webu (Gemini)

1. Napiš zadání tak, aby se dalo zkontrolovat: co přesně hledat, kolik bodů,
   **ke každému tvrzení URL, kterou skutečně otevřel**, česky, stručně. Řekni,
   pro koho výsledek je. Jména a osobní údaje lidí do zadání nedávej.
2. Zavolej `scripts/gemini.ps1` s výchozím modelem, výstup do souboru
   (`-Vystup`), ať ho nemusíš držet v kontextu celý.
3. **Ověř odkazy:** každou URL zkus načíst (`curl -L`, kód 200). Neplatné
   vyhoď, nevydávej je za zdroj. Gemini odkazy vymýšlí (`pasti.md`).
4. Fakta, na kterých něco stavíš, zkontroluj na otevřeném zdroji.
5. „Co lidé hledají“ nebo „kolik to stojí“ od Gemini je odhad z článků
   a diskusí, ne data. Čísla ber jen z původního zdroje.
6. Člověku podej výsledek s poznámkou, co dělalo Gemini a co jsi ověřil.
