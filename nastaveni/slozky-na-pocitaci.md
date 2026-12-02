# Složky na počítači

Jen pro desktopovou appku Claude. Na počítači jsou dvě místa a nepletou se:

| | Co to je | Kde | Kdo ho určuje |
|---|---|---|---|
| **Složka s nastavením** | nastavení appky, globální pravidla, paměť | `C:\Users\<účet>\.claude` a složky appky v `AppData` | appka, nevolí se |
| **Datová složka Clauda** | všechno, co Claude vytvoří: pracovní soubory, repo se skilly, nástroje, klíče | určí člověk na začátku | člověk, jednou |

Ve skillech z Jumpstart by Bara se datová složka píše jako **`<datová složka>`**.
Nikde není pevná cesta.

## 1. Zeptej se, než cokoli založíš

Nabídni:

- **`C:\Claude`**: počítač používá jen tenhle člověk.
- **`C:\Users\<jeho účet>\Claude`**: počítač používá i někdo další. Do uživatelského
  profilu ostatní účty nevidí.
- **Jiná cesta**, třeba na druhém disku, když je systémový disk malý.

Když složka, kterou člověk zvolil, už existuje a něco v ní je, zastav se a zeptej,
čí to je. Když na počítači existuje `C:\Claude` a člověk zvolil jinou cestu,
patří někomu jinému: nic v ní nečti, neměň a nepoužívej.

## 2. Co pod ní vznikne

```
<datová složka>\
  Claude-<NázevPočítače>\     pracovní složka, tady se zakládají session
    temp\                     dočasné věci, smí se mazat
    nastroje\                 programy pro skilly (ffmpeg a podobně), až budou potřeba
    <projekt>\                pracovní soubory jednotlivých projektů
  <jméno>-claude-skills\      repo s vlastními skilly (zakládá skill-publishing)
  tajne\                      klíče k nástrojům (jen když je potřeba, viz skill nastroje)
```

- Název počítače zjisti z `$env:COMPUTERNAME`. Na sdíleném počítači přidej jméno
  člověka (`Claude-<NázevPočítače>-<jméno>`), ať je v seznamu session vidět, čí je.
- `tajne\` zakládá a plní člověk v okně mimo appku. Claude soubory v ní nečte,
  nikam je nekopíruje a složka nesmí do žádného repa.
- Session vždy v pracovní složce, ne v podsložce. Paměť je vázaná na složku,
  ve které session běží; jinde se nenačte.

## 3. Zapiš ji na jedno místo

Hned po založení ulož obě cesty do proměnných prostředí uživatele. Skilly a skripty
si je odtud berou:

```powershell
[Environment]::SetEnvironmentVariable('CLAUDE_DATA',  '<datová složka>', 'User')
[Environment]::SetEnvironmentVariable('CLAUDE_PRACE', '<datová složka>\Claude-<NázevPočítače>', 'User')
```

Nově nastavenou proměnnou uvidí až znovu spuštěná appka. Do té doby ji čti takhle:
`[Environment]::GetEnvironmentVariable('CLAUDE_DATA','User')`.

Stejné dvě cesty zapiš do instrukcí pro Clauda (oddíl Kde pracuju) a řekni
člověku, ať v appce přidá pracovní složku mezi důvěryhodné složky (když se appka
zeptá, nebo v nastavení appky), ne celý disk.

Když později potřebuješ cestu a nevíš ji: přečti `CLAUDE_DATA`. Když není nastavená,
zeptej se člověka. Nehádej a nic nezakládej naslepo.

## 4. Pořádek

- Velké soubory jen do pracovní složky projektu nebo do `temp`. Nikdy do repa
  a nikdy do složky s nastavením.
- Po dokončení práce řekni, co po ní zůstalo a kolik to zabírá, a zeptej se, co smazat.
  Sám hotové výstupy nemaž.
- Žádné synchronizované složky (Google Disk pro počítač apod.) jako pracovní místo.
