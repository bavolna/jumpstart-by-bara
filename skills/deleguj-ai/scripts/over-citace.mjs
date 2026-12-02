// node over-citace.mjs <prepis.md> <citace.md>
// Ověří, že každá citace v „…“ je v přepisu doslova (bez ohledu na uvozovky, mezery, značky seznamu a časy).
// Bere každý řádek, který obsahuje „ — co nesedí, je NE (exit 1). Na konci počet zkontrolovaných citací.
import fs from 'node:fs';
const CAS = /\(?\b\d+:\d\d(:\d\d)?(\s*[–-]\s*\d+:\d\d(:\d\d)?)?\b\)?/g;
const norm = s => s.normalize('NFC').replace(CAS, ' ').replace(/[„“”"‚‘’'*]/g, '').replace(/[–—]/g, '-').replace(/\s+/g, ' ').trim().toLowerCase();
const [prepisF, citaceF] = process.argv.slice(2);
if (!prepisF || !citaceF) { console.log('Použití: node over-citace.mjs <prepis.md> <citace.md>'); process.exit(2); }
const prepis = norm(fs.readFileSync(prepisF, 'utf8'));
const radky = fs.readFileSync(citaceF, 'utf8').split('\n').map(l => l.trim()).filter(l => l.includes('„'));
if (!radky.length) { console.log('Nenašel jsem žádný řádek s citací v „…“.'); process.exit(1); }
let spatne = 0;
for (const r of radky) {
  const od = r.indexOf('„') + 1, po = r.lastIndexOf('“');
  const c = norm(po > od ? r.slice(od, po) : r.slice(od));
  const vety = c.split(/(?<=[.?!])\s+/).filter(Boolean);
  const cela = c.length > 0 && prepis.includes(c);
  if (!cela) spatne++;
  console.log(`${cela ? 'DOSLOVA' : 'NE'} (vět nalezeno ${vety.filter(v => prepis.includes(v)).length}/${vety.length}): ${r.slice(0, 80)}`);
}
console.log(`Zkontrolováno ${radky.length} citací, nesedí ${spatne}.`);
process.exit(spatne ? 1 : 0);
