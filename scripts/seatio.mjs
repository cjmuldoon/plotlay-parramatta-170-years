// Node io for core/boundaries.js and core/seatshape.js: the boundary files from R2 (plotlay-data Worker), the box
// indexes from the local app server's assets (INDEX_PATH), with a disk cache so repeated runs fetch nothing twice.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
export function makeIo(repo, { base = 'http://localhost:8093', cache = '.cache/boundaries' } = {}) {
    fs.mkdirSync(cache, { recursive: true });
    const key = (s) => path.join(cache, crypto.createHash('sha1').update(s).digest('hex'));
    const get = async (url, init) => { const r = await fetch(url, init); if (!r.ok && r.status !== 206) throw new Error(`${r.status} ${url}`); return r; };
    const memo = async (k, f) => { const p = key(k); if (fs.existsSync(p)) return fs.readFileSync(p); const b = Buffer.from(await f()); fs.writeFileSync(p, b); return b; };
    return {
        text: async (url) => (await memo(url, async () => new TextEncoder().encode(await (await get(url)).text()))).toString('utf8'),
        index: async (id) => { const B = await import(path.join(repo, 'src/core/boundaries.js')); return JSON.parse((await memo('idx' + id, async () => new TextEncoder().encode(await (await get(`${base}/${B.INDEX_PATH}${id}.json`)).text()))).toString('utf8')); },
        range: async (url, s, e) => new Uint8Array(await memo(`${url}#${s}-${e}`, async () => await (await get(url, { headers: { Range: `bytes=${s}-${e - 1}` } })).arrayBuffer())),
    };
}
