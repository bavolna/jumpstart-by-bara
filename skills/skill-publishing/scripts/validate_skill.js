#!/usr/bin/env node
/**
 * Validace SKILL.md proti pravidlům uploaderu skillů v Claude appce — Node verze.
 * Nativní cesta pro Claude Code na Windows: python3 tam NENÍ (je to Store stub,
 * který vypíše „Python nebyl nalezen"), zatímco node tam je vždycky — Claude Code
 * na něm sám běží. Ekvivalent pro Cowork je scripts/validate_skill.py — stejné
 * kontroly, stejné verdikty, stejné exit kódy.
 *
 * Použití:
 *   node validate_skill.js <cesta> [další cesty...]
 *
 * Cesta může být cokoli z toho — skript si sám pozná, co dostal:
 *   skills/muj-skill/           jedna složka skillu
 *   skills/muj-skill/SKILL.md   přímo soubor
 *   skills/                     kontejner → projede všechny skilly uvnitř
 *   ~/.claude/skills            živá vrstva → najde skilly bez ohledu na to,
 *                               jestli leží v kořeni, v synced/ nebo
 *                               v synced/<bucket>/ (hloubka až 3)
 *
 * Rozložení živé vrstvy se NEHÁDÁ a neskládá se glob — cestu dej co nejvýš
 * a hledání nech na skriptu.
 *
 * Exit 0 = vše prošlo, 1 = aspoň jedna chyba NEBO nebyl nalezen žádný skill.
 * Nulový nález je vždycky chyba, ne dobrá zpráva.
 */
const fs = require('fs');
const os = require('os');
const path = require('path');

const ALLOWED = new Set(['name', 'description', 'license', 'allowed-tools', 'metadata', 'compatibility']);
const DESC_MAX = 1024, NAME_MAX = 64, COMPAT_MAX = 500, WARN_RATIO = 0.9;
const SKIP_DIRS = new Set(['node_modules', '__pycache__', '.git', '.trash', 'evals', '.venv']);
const MAX_DEPTH = 3;

// Délky se měří v UTF-16 code units (JS .length) — emoji se počítá jako 2.
// Uploader neříká, jestli počítá code pointy nebo UTF-16 jednotky; bereme tu
// vyšší z obou, ať se případná chyba stane na bezpečné straně. Python verze
// dopočítává totéž funkcí delka_utf16(), takže obě vrací shodná čísla.

/** Složí YAML folded scalar (>) na jeden řádek — stejně, jako to udělá parser. */
function fold(block) {
  const out = [], buf = [];
  for (const line of block.split('\n')) {
    const s = line.trim();
    if (!s) { out.push(buf.join(' ')); buf.length = 0; out.push('\n'); }
    else buf.push(s);
  }
  out.push(buf.join(' '));
  return out.join('').trim();
}

/** Vrátí dict klíč → hodnota. Umí plain, kvótované i folded (>) skaláry. */
function parseFrontmatter(text) {
  const m = /^---\n([\s\S]*?)\n---/.exec(text);
  if (!m) return null;
  const out = {};
  let key = null, block = [];
  for (const line of m[1].split('\n')) {
    const top = /^([A-Za-z0-9_-]+):(.*)$/.exec(line);
    if (top && !/^[ \t]/.test(line)) {
      if (key !== null) out[key] = fold(block.join('\n'));
      key = top[1];
      const rest = top[2].trim();
      block = [];
      if (['>', '|', '>-', '|-', ''].includes(rest)) continue;
      out[key] = rest.replace(/^['"]|['"]$/g, '');
      key = null;
    } else if (key !== null) block.push(line);
  }
  if (key !== null) out[key] = fold(block.join('\n'));
  return out;
}

/** Kolik SKILL.md je ve stromu skillu (pomocné složky se nepočítají). */
function pocetSkillMd(dir) {
  let n = 0;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.isDirectory()) {
      if (SKIP_DIRS.has(e.name)) continue;
      n += pocetSkillMd(path.join(dir, e.name));
    } else if (e.name === 'SKILL.md') n++;
  }
  return n;
}

/** Vrátí složky skillů. Cesta smí být skill, kontejner i kořen živé vrstvy. */
function najdiSkilly(cesta, depth = 0) {
  if (path.basename(cesta) === 'SKILL.md') return [path.dirname(cesta)];
  let st;
  try { st = fs.statSync(cesta); } catch { return []; }
  if (!st.isDirectory()) return [];
  if (fs.existsSync(path.join(cesta, 'SKILL.md'))) return [cesta];
  if (depth >= MAX_DEPTH) return [];
  const nalez = [];
  let deti;
  try { deti = fs.readdirSync(cesta, { withFileTypes: true }); } catch { return []; }
  for (const e of deti.sort((a, b) => a.name.localeCompare(b.name))) {
    if (!e.isDirectory() || SKIP_DIRS.has(e.name)) continue;
    nalez.push(...najdiSkilly(path.join(cesta, e.name), depth + 1));
  }
  return nalez;
}

function validate(dir) {
  const errs = [], warns = [];
  const hotovo = (e) => ({ errs: e, warns, delka: 0 });

  const pocet = pocetSkillMd(dir);
  if (pocet !== 1) return hotovo([`SKILL.md nalezen ${pocet}×, uploader chce právě 1`]);

  const raw = fs.readFileSync(path.join(dir, 'SKILL.md'), 'utf8');
  if (raw.charCodeAt(0) === 0xfeff)
    return hotovo(['soubor začíná BOM — ulož ho jako UTF-8 bez BOM ' +
      '(PowerShell: Set-Content -Encoding utf8NoBOM)']);

  const fm = parseFrontmatter(raw.replace(/\r\n/g, '\n'));
  if (!fm) return hotovo(['chybí nebo je rozbitý YAML frontmatter']);

  const unknown = Object.keys(fm).filter(k => !ALLOWED.has(k)).sort();
  if (unknown.length) errs.push(`nepovolené klíče ve frontmatteru: ${unknown.join(', ')}`);

  const name = (fm.name || '').trim();
  const slozka = path.basename(path.resolve(dir));
  if (!name) errs.push("chybí 'name'");
  else {
    if (!/^[a-z0-9-]+$/.test(name)) errs.push(`name '${name}' není kebab-case (malá písmena, číslice, pomlčky)`);
    if (name.startsWith('-') || name.endsWith('-') || name.includes('--'))
      errs.push(`name '${name}' nesmí začínat/končit pomlčkou ani mít dvě za sebou`);
    if (name.length > NAME_MAX) errs.push(`name má ${name.length} znaků, max ${NAME_MAX}`);
    if (name !== slozka)
      warns.push(`název složky '${slozka}' se neshoduje s name '${name}' ` +
        `— zip musí mít v kořeni složku se jménem skillu`);
  }

  const desc = (fm.description || '').trim();
  const delka = desc.length;
  if (!desc) errs.push("chybí 'description'");
  else {
    if (desc.includes('<') || desc.includes('>')) errs.push('description obsahuje < nebo > (uploader odmítne)');
    if (delka > DESC_MAX) errs.push(`description má ${delka} znaků, max ${DESC_MAX} — zkrať o ${delka - DESC_MAX}`);
    else if (delka > DESC_MAX * WARN_RATIO)
      warns.push(`description má ${delka} znaků (${Math.round(100 * delka / DESC_MAX)} % stropu) ` +
        `— do limitu ${DESC_MAX} zbývá ${DESC_MAX - delka}`);
  }

  const compat = (fm.compatibility || '').trim();
  if (compat && compat.length > COMPAT_MAX)
    errs.push(`compatibility má ${compat.length} znaků, max ${COMPAT_MAX}`);

  return { errs, warns, delka };
}

function main(argv) {
  const cile = (argv.length ? argv : ['.']).map(a =>
    a.startsWith('~') ? path.join(os.homedir(), a.slice(1)) : a);
  const skilly = [];
  for (const c of cile) {
    if (!fs.existsSync(c)) { console.log(`✗ cesta neexistuje: ${c}`); return 1; }
    for (const s of najdiSkilly(path.resolve(c))) if (!skilly.includes(s)) skilly.push(s);
  }

  if (!skilly.length) {
    console.log('✗ Na zadané cestě není žádný skill (složka se SKILL.md).');
    console.log('  Nulový nález je špatná cesta, ne zelený audit — zkus cestu o úroveň výš,');
    console.log('  třeba ~/.claude/skills nebo kořen repa. Hledá se do hloubky 3.');
    return 1;
  }

  skilly.sort((a, b) => path.basename(a).localeCompare(path.basename(b)));
  let chyb = 0, varov = 0;
  for (const s of skilly) {
    const { errs, warns, delka } = validate(s);
    const jmeno = path.basename(s);
    if (errs.length) { chyb++; console.log(`✗ ${jmeno}`); errs.forEach(e => console.log(`    CHYBA: ${e}`)); }
    else if (warns.length) { varov++; console.log(`! ${jmeno}  (description ${delka})`); warns.forEach(w => console.log(`    POZOR: ${w}`)); }
    else console.log(`✓ ${jmeno}  (description ${delka})`);
  }

  console.log(`\nzkontrolováno: ${skilly.length} · varování: ${varov} · chybných: ${chyb}`);
  console.log(`validátor: validate_skill.js (Node ${process.version})`);
  return chyb ? 1 : 0;
}

process.exit(main(process.argv.slice(2)));
