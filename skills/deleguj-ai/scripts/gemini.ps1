# Zavola Gemini (Antigravity CLI) bez okna a vrati odpoved.
# Pouziti:
#   powershell -NoProfile -ExecutionPolicy Bypass -File gemini.ps1 -ZadaniSoubor zadani.txt -Nastaveni settings-cteni-webu.json -PracovniSlozka <slozka> [-Exe agy.exe] [-Model ...] [-Json] [-Vystup soubor.md] [-LimitSekund 600]
#   -Zadani '...'        kratke zadani bez uvozovek
#   -ZadaniSoubor ...    zadani ze souboru UTF-8; bezpecne pro uvozovky. Max ~30 000 znaku -> dlouhy text jen pres 'Precti soubor ...'
#   -Nastaveni ...       soubor s opravnenimi (vyplneny vzor settings-cteni-webu.vzor.json): prikazy a zapis zakazane, citliva mista zakazana
#   -PracovniSlozka ...  slozka, ve ktere Gemini bezi a kam se davaji texty ke cteni
# S -Vystup vypise jen cestu a delku (-Vystup ma prednost pred -Json).
param(
  [string]$Zadani,
  [string]$ZadaniSoubor,
  [Parameter(Mandatory = $true)][string]$Nastaveni,
  [Parameter(Mandatory = $true)][string]$PracovniSlozka,
  [string]$Exe,
  [string]$Model = "gemini-3.8-flash-medium",
  [switch]$Json,
  [string]$Vystup,
  [int]$LimitSekund = 600
)
$ErrorActionPreference = "Stop"
if ($ZadaniSoubor) { $Zadani = Get-Content $ZadaniSoubor -Raw -Encoding utf8 }
if (-not $Zadani) { throw "Chybi -Zadani nebo -ZadaniSoubor." }

if (-not $Exe) {
  $vedle = @("agy.exe", "antigravity.exe") | ForEach-Object { Join-Path $PSScriptRoot $_ } | Where-Object { Test-Path $_ } | Select-Object -First 1
  if ($vedle) { $Exe = $vedle }
  else {
    $c = Get-Command agy.exe, agy, antigravity.exe, antigravity -ErrorAction SilentlyContinue | Where-Object { $_.CommandType -eq 'Application' } | Select-Object -First 1
    if ($c) { $Exe = $c.Source }
  }
}
if (-not $Exe -or -not (Test-Path $Exe)) { throw "Nenasel jsem agy.exe ani antigravity.exe. Zadej cestu pres -Exe." }
if (-not (Test-Path $Nastaveni)) { throw "Soubor s opravnenimi neexistuje: $Nastaveni" }
$setText = Get-Content $Nastaveni -Raw -Encoding utf8
if ($setText -match '<[A-Z_]+>') { throw "Soubor s opravnenimi ma nevyplnene zastupne cesty (napr. <PROFIL>). Vypln je podle nastroje/gemini.md." }
if ($setText -notmatch 'command\(\*\)' -or $setText -notmatch 'write_file\(\*\)') { throw "Soubor s opravnenimi nezakazuje prikazy nebo zapis (command(*), write_file(*)). Nespoustim." }

New-Item -ItemType Directory -Force $PracovniSlozka | Out-Null
$out = Join-Path $PracovniSlozka ("out-" + [guid]::NewGuid() + ".json")
$err = "$out.err"

# Escapovani podle pravidel CreateProcess: zpetna lomitka pred " a na konci se zdvoji, " -> \"
function Arg([string]$s) { '"' + (($s -replace '(\\*)"', '$1$1\"') -replace '(\\+)$', '$1$1') + '"' }
# -p az na konci, at pripadna chyba v zadani nespolkne nastaveni
$arg = @('--settings', (Arg $Nastaveni), '--model', (Arg $Model), '--output-format', 'json', '-p', (Arg $Zadani))
$p = Start-Process $Exe -ArgumentList $arg -WorkingDirectory $PracovniSlozka -NoNewWindow -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
if (-not $p.WaitForExit($LimitSekund * 1000)) { $p.Kill(); Remove-Item $out, $err -ErrorAction SilentlyContinue; throw "Gemini neodpovedelo do $LimitSekund s." }

$raw = Get-Content $out -Raw -Encoding utf8
$e2  = Get-Content $err -Raw -ErrorAction SilentlyContinue
Remove-Item $out, $err -ErrorAction SilentlyContinue
if (-not $raw) { throw "Gemini nevratilo nic. stderr: $e2" }
$r = $raw | ConvertFrom-Json
if ($r.denied_actions) { [Console]::Error.WriteLine("VAROVANI: Zamitnute akce: " + (($r.denied_actions | ForEach-Object { $_.display_name }) -join ", ")) }
if (-not $r.response) { [Console]::Error.WriteLine("VAROVANI: Prazdna odpoved, status $($r.status). stderr: $e2") }

[Console]::OutputEncoding = [Text.Encoding]::UTF8
if ($Vystup) { $r.response | Out-File -Encoding utf8 $Vystup; "Ulozeno: $Vystup ($($r.response.Length) znaku)" } elseif ($Json) { $raw } else { $r.response }
