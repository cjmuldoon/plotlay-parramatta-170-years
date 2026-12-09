// An election showcase's in-app example (templates/<slug>), built with Plotlay's own engine: tables from the build's
// CSVs (columns named in a table's `text` kept as text, as the app keeps a typed column), charts from the same specs the
// showcase pictures use, saved views; written as project.json with each table a packed blob beside it.
//   node make_example.mjs <plotlay repo> <example.json>
// example.json: { slug, name, lat, lng, zoom, basemap, open, tables: [{ key, csv, name, credit, text: [] }],
//                 charts: [{ table, spec }], extend?: path to a module exporting extend(p, ctx) for layers and views }
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [PL, CFG] = process.argv.slice(2);
const imp = (f) => import(pathToFileURL(path.join(PL, f)).href);
const PF = await imp('src/core/packformat.js'), A = await imp('src/core/agent.js'), J = await imp('src/core/datajoin.js'), T = await imp('src/core/tables.js'), CS = await imp('src/core/charts.js');
const cfg = JSON.parse(fs.readFileSync(CFG, 'utf8')), base = path.dirname(path.resolve(CFG));
// (a CSV read as the app reads it, then the named columns put back as the text they were)
function readTable(file, name, text = []) {
    const raw = fs.readFileSync(path.resolve(base, file), 'utf8');
    const t = J.readCsvTable(raw, { name });
    if (!text.length) return t;
    const rows = PF.csvRows(raw.replace(/^\uFEFF/, ''));
    const head = rows[0].map((h) => String(h).trim()), body = rows.slice(1).filter((r) => r.some((c) => String(c).trim() !== ''));
    t.columns.forEach((c, k) => { if (!text.includes(c.name)) return; c.type = 'text'; const hi = head.indexOf(c.name); t.rows.forEach((r, i) => { r[k] = body[i][hi] === '' ? null : String(body[i][hi]).trim(); }); });
    return t;
}
const p = A.newProject({ name: cfg.name, lat: cfg.lat, lng: cfg.lng, basemap: cfg.basemap || 'paper' });
p.view = { center: [cfg.lat, cfg.lng], zoom: cfg.zoom || 5 };
const blobs = {}, files = {}, byKey = {};
for (const tb of cfg.tables) {
    const table = readTable(tb.csv, tb.name, tb.text || []), blob = `bt_${tb.key}`;
    const { table: rec } = T.addTable(p, { table, blob, name: tb.name, credit: tb.credit, id: `tb_${tb.key}` });
    byKey[tb.key] = { rec, table, blob };
    files[blob] = `${tb.key}-table.txt`; blobs[blob] = J.packTable(table);
}
for (const ch of cfg.charts) CS.addChart(p, { ...ch.spec, source: `table:${byKey[ch.table].rec.id}`, name: ch.name || ch.spec.title });
if (cfg.extend) { const m = await import(pathToFileURL(path.resolve(base, cfg.extend)).href); await m.extend(p, { PL, imp, byKey, blobs, files, J, cfg }); }
delete p.cloud;
const out = path.join(PL, 'templates', cfg.slug); fs.mkdirSync(out, { recursive: true });
for (const [b, f] of Object.entries(files)) fs.writeFileSync(path.join(out, f), blobs[b]);
fs.writeFileSync(path.join(out, 'project.json'), JSON.stringify({ format: 'map-overlay-project', version: 1, project: p, blobs: files }));
console.log(cfg.slug, 'tables', cfg.tables.length, 'charts', p.charts.length, 'bytes', Object.values(blobs).reduce((a, b) => a + b.length, 0));
