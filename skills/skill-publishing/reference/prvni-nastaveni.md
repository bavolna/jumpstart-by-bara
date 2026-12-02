# První nastavení (jednou, s člověkem)

Spouští se, když v `~/.claude/CLAUDE.md` chybí sekce „Moje skilly“ nebo v ní chybí
GitHub či složka s repem. **Jen na počítači** (Claude appka, záložka Code). Když
běžíš jinde, řekni člověku, že nastavení uděláte u počítače.

Každý krok nejdřív ověř a hotové přeskoč. Příkazy níž jsou pro Windows; na Macu
použij `brew install git node gh` a stejné příkazy `gh`.

## Krok 0: Jméno

Zeptej se, jak se člověk jmenuje a jak ho oslovovat, pokud to nevíš. Z křestního jména
bez diakritiky malými písmeny je `<jméno>` pro název repa (Jiří → `jiri`).

## Krok 1: Git, Node a GitHub CLI

Ověř `git --version`, `node --version`, `gh --version`. Co chybí, nainstaluj:

```powershell
winget install --id Git.Git -e --source winget --accept-source-agreements --accept-package-agreements
winget install --id OpenJS.NodeJS.LTS -e --source winget --accept-source-agreements --accept-package-agreements
winget install --id GitHub.cli -e --source winget --accept-source-agreements --accept-package-agreements
```

Řekni předem: „Vyskočí okno, jestli povolit změny. Klikni Ano.“ Po instalaci dej
na začátek každého příkazu s git, gh nebo node obnovu cest:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
```

Když to nepomůže, člověk appku zavře, znovu otevře a napíše „pokračuj v nastavení“.

## Krok 2: Účet a přihlášení ke GitHubu

Když člověk GitHub účet nemá, ať si ho založí sám na `github.com` (Sign up).
Heslo ani kód z e-mailu ti nepíše.

Ověř `gh auth status`. Když není přihlášený, otevři **samostatné okno**:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
$gh = (Get-Command gh).Source
Start-Process powershell -ArgumentList '-NoExit','-Command',"& '$gh' auth login --hostname github.com --git-protocol https --web"
```

Proveď člověka:

1. „Otevřelo se ti okno. Otázky potvrzuj klávesou Enter.“
2. „Okno ukáže kód a otevře prohlížeč. Kód tam opiš.“
3. „Na GitHubu klikni Authorize. Heslo zadávej jen tam, ne mně.“
4. „Až okno napíše *Logged in as…*, zavři ho a napiš mi hotovo.“

Výstup toho okna nečti. Po „hotovo“ spusť `gh auth status` a `gh auth setup-git`.
Účet zjisti přes `gh api user --jq .login` a ověř u člověka, že je to ten správný.

## Krok 3: Repo na skilly

Repo patří do datové složky Clauda (proměnná `CLAUDE_DATA`, viz
`nastaveni/slozky-na-pocitaci.md` v repu Jumpstart by Bara). Když není nastavená,
zeptej se, ve které složce má repo ležet; ne do složky synchronizované přes
OneDrive (často Dokumenty). Nic nezakládej naslepo. Složka repa: `<složka>\<jméno>-claude-skills`.

```powershell
gh repo view <jméno>-claude-skills; $LASTEXITCODE
```

- „Could not resolve to a Repository“ → založ:
  ```powershell
  Set-Location "<složka>"
  gh repo create <jméno>-claude-skills --private --description "Moje skilly pro Clauda" --clone
  git -C "<složka>\<jméno>-claude-skills" branch -M main
  ```
- `0` → existuje: `gh repo clone <jméno>-claude-skills "<složka>\<jméno>-claude-skills"`
  (když složka už existuje, jen `git pull`). Co v repu je, nepřepisuj.
- Jiná chyba → nic nezakládej a řeš ji.

⛔ **Repo musí být soukromé.** Ověř `gh repo view <jméno>-claude-skills --json visibility` → `PRIVATE`.
Když není, dál nepokračuj a řekni to člověku: skilly můžou obsahovat jeho
pracovní postupy a nemají být vidět veřejně.

Podpis commitů bez e-mailu člověka:

```powershell
$u = gh api user | ConvertFrom-Json
git -C "<složka>\<jméno>-claude-skills" config user.name  $u.login
git -C "<složka>\<jméno>-claude-skills" config user.email "$($u.id)+$($u.login)@users.noreply.github.com"
```

V repu má být `README.md` (co tu je, skilly leží ve `skills/<název>/`) a složka `skills`.
Úplně první uložení je `git push -u origin main`.

## Krok 4: Jak se skilly dostanou do appky

Vysvětli dvě cesty a nech člověka vybrat:

- **Zip:** po každé nové verzi mu připravíš zip a on ho nahraje v appce (pár kliknutí).
- **Marketplace:** jednou přidá svoje repo do appky a nové verze pak dostává bez zipů (na webu by měly chodit samy,
  v desktopové appce klikne **Check for updates**).
  Postup je v `marketplace.md`, část „Vlastní repo jako marketplace“.

Řekni jednou větou, že do appky nahrává vždy člověk; Claude v nastavení appky
klikat nesmí, ani přes prohlížeč.

## Krok 5: Zapsat nastavení

Do `~/.claude/CLAUDE.md` (soubor založ, když neexistuje; co v něm je, nepřepisuj)
přidej sekci „Moje skilly“ podle vzoru v SKILL.md, sekce Nastavení.

Na závěr řekni člověku, co teď má: soukromé úložiště na GitHubu (s odkazem), jak se
mu skilly dostanou do appky a že od teď stačí říct „ulož skill“.
