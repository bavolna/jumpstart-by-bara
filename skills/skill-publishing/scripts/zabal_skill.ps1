# Zabali skill do zipu pro nahrani do Claude appky (Windows PowerShell 5.1 i 7).
# Pouziti:
#   powershell -ExecutionPolicy Bypass -File zabal_skill.ps1 -Repo "<datova slozka>\jmeno-claude-skills" -Nazev "muj-skill" -Verze "1.2"
# Volitelne: -Cil "<slozka>" (vychozi: Stazene soubory), -BezPruzkumnika (neotvirat Explorer).
# Zip ma v koreni jednu slozku pojmenovanou jako skill a v cestach jen dopredna lomitka;
# skript to po zabaleni sam overi. Soubor je schvalne bez diakritiky (PS 5.1 cte skript v ANSI).
param(
  [Parameter(Mandatory = $true)][string]$Repo,
  [Parameter(Mandatory = $true)][string]$Nazev,
  [Parameter(Mandatory = $true)][string]$Verze,
  [string]$Cil = (Join-Path $env:USERPROFILE 'Downloads'),
  [switch]$BezPruzkumnika
)
$ErrorActionPreference = 'Stop'

$Verze = $Verze.TrimStart('v', 'V')
$src = Join-Path $Repo "skills\$Nazev"
if (-not (Test-Path (Join-Path $src 'SKILL.md'))) {
  # repo s podslozkami: skilly\<skupina>\<nazev>
  $tym = @(Get-ChildItem -Path (Join-Path $Repo 'skilly') -Directory -ErrorAction SilentlyContinue | ForEach-Object { Join-Path $_.FullName $Nazev } | Where-Object { Test-Path (Join-Path $_ 'SKILL.md') })
  if ($tym.Count -eq 1) { $src = $tym[0] }
}
if (-not (Test-Path (Join-Path $src 'SKILL.md'))) { throw "Nenasel jsem SKILL.md skillu $Nazev ve skills\ ani skilly\*\ - spatny nazev skillu nebo slozka s repem." }
New-Item -ItemType Directory -Force $Cil | Out-Null
$out = Join-Path $Cil "$Nazev-v$Verze.zip"
if (Test-Path $out) { [System.IO.File]::Delete($out) }

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$sep = [char]92; $fwd = [char]47
$base = (Resolve-Path $src).Path
$zip = [System.IO.Compression.ZipFile]::Open($out, 'Create')
try {
  foreach ($f in (Get-ChildItem -Path $src -Recurse -File -Force)) {
    $rel = $f.FullName.Substring($base.Length).Trim($sep)
    if ($rel -match '(^|\\)(__pycache__|node_modules|evals|\.git)(\\|$)|\.pyc$|(^|\\)\.DS_Store$') { continue }
    [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $f.FullName, $Nazev + $fwd + $rel.Replace($sep, $fwd), 'Optimal')
  }
} finally { $zip.Dispose() }

$z = [System.IO.Compression.ZipFile]::OpenRead($out)
$bad   = @($z.Entries | Where-Object { $_.FullName.Contains([string]$sep) })
$roots = @($z.Entries | ForEach-Object { $_.FullName.Split($fwd)[0] } | Sort-Object -Unique)
$pocet = $z.Entries.Count
$z.Dispose()
"zpetna lomitka: $($bad.Count) | koren zipu: $($roots -join ', ') | souboru: $pocet"
if ($bad.Count -or $roots.Count -ne 1 -or $roots[0] -ne $Nazev) { throw 'Zip nema spravny tvar - do appky ho nenahravat.' }
"HOTOVO: $out"
if (-not $BezPruzkumnika) { Start-Process explorer.exe "/select,`"$out`"" }
exit 0
