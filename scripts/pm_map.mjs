// The Parramatta example's map: the seat's boundaries at every NSW general election Plotlay holds them for (1859 to
// 1877 from the Electoral Act 1858, drawn by Plotlay; 1988 on, seven sets), each coloured by the party family that won
// it, stepped on the Map key's time slider. Shapes from core/seatshape.js (addSeatShapes, the app's Historical seats):
// only exact matches, the boundaries in force at that election; an election with no exact set is left off the map
// rather than drawn inside lines from another year, and the page says which. Used by make_example.mjs (extend).
import fs from 'node:fs';
import path from 'node:path';
import { makeIo } from './seatio.mjs';
const BUILD = '.';
export async function extend(p, { PL, imp, blobs, files, J }) {
    const B = await imp('src/core/boundaries.js'), S = await imp('src/core/seatshape.js'), DJ = await imp('src/core/datajoin.js'), ST = await imp('src/core/datastyle.js');
    const io = makeIo(PL), manifest = JSON.parse(await io.text(B.BOUNDARY_BASE + 'manifest.json'));
    const names = await S.loadSeatNames({ manifest, io }); names.places = await S.loadPlaces({ manifest, io });
    const lines = fs.readFileSync(path.join(BUILD, 'parramatta_contests.csv'), 'utf8').trim().split('\n'), head = lines[0].split(',');
    const col = (r, n) => r[head.indexOf(n)];
    const gens = lines.slice(1).map((l) => l.split(',')).filter((r) => col(r, 'kind') === 'general');
    const res = await S.seatShapes(gens.map((r) => ({ jurisdiction: 'nsw', seat: 'Parramatta', date: col(r, 'date') })), { manifest, io, names, geometry: true });
    const exact = res.map((x, i) => ({ x, r: gens[i] })).filter((o) => o.x.method === 'exact');
    // one shape per set of lines, keyed by the first election it was used at
    const firstOf = new Map(); for (const o of exact) if (!firstOf.has(o.x.set)) firstOf.set(o.x.set, o.x);
    const made = S.addSeatShapes(p, [...firstOf.values()], { name: 'Parramatta, the boundaries of each election', manifest });
    const keyOf = (x) => `Parramatta ${firstOf.get(x.set).date.slice(0, 4)}`;
    const short = (f) => (f === 'Liberal and forerunners' ? 'Liberal' : f);
    const csv = 'seat,year,won_by,winner,votes_cast,margin_pct\n' + exact.map(({ x, r }) => [keyOf(x), col(r, 'year'), short(col(r, 'winner_family')), col(r, 'winners'), Math.round(+col(r, 'votes_cast')), col(r, 'margin_pct')].join(',')).join('\n');
    const table = DJ.readCsvTable(csv, { name: 'Parramatta at each election' }), blob = 'bt_pmseatmap1';
    { const yi = table.columns.findIndex((c) => c.name === 'year'); table.columns[yi].type = 'text'; table.columns[yi].order = exact.map(({ r }) => col(r, 'year')); const raw = csv.split('\n').slice(1); table.rows.forEach((row, i) => { row[yi] = raw[i].split(',')[1]; }); }
    const link = DJ.linkDataset(p, { layer: made.layer_id, table, blob, name: 'Who won', key: 'seat', form: 'long', date: 'year', values: ['votes_cast', 'margin_pct'], period: 'value' });
    blobs[blob] = J.packTable(table); files[blob] = 'pmseatmap-table.txt';
    ST.setColumnLabels(p, { layer: made.layer_id, labels: [{ column: 'won_by', dataset: link.dataset.id, label: 'Won by' }] });
    ST.setDataStyle(p, { layer: made.layer_id, by: `data:${link.dataset.id}:won_by`, colours: 'party', date: exact[exact.length - 1].r[head.indexOf('year')], labels: 'none', filter: { hide: ['No data'] }, opacity: 0.55 }, { [link.dataset.id]: table });
    const dl = p.dataLayers.find((d) => d.id === made.layer_id);
    dl.style.title = 'Won by';
    const out = { generals: gens.length, exact: exact.length, sets: [...firstOf.keys()], first_exact: exact[0].r[head.indexOf('year')], counts: S.methodCounts(res), credit: exact[0].x.credit, rows: table.rows.length, report: link.report };
    fs.writeFileSync(path.join(BUILD, 'map_counts.json'), JSON.stringify(out, null, 1));
    console.log('map', JSON.stringify(out));
}
