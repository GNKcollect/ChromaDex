// Test du découpage « Range » de worker.js avec un faux Cloudflare : node tools/worker/test_range.mjs
import assert from 'node:assert';
import w from '../../worker.js';
const N = 300000, data = new Uint8Array(N).map((_, i) => i % 251);
const env = (len) => ({ ASSETS: { fetch: async () => {
  // fichier envoyé par petits paquets, comme Cloudflare
  let i = 0; const body = new ReadableStream({ pull(c) { if (i >= N) return c.close(); c.enqueue(data.slice(i, i + 7000)); i += 7000; } });
  return new Response(body, { status: 200, headers: len ? { 'Content-Length': String(N), 'Content-Type': 'image/png' } : { 'Content-Type': 'image/png' } });
} } });
for (const len of [1, 0]) for (const [a, b] of [[0, 99], [6999, 7001], [123456, 140000], [N - 10, N + 50], [N + 5, N + 9]]) {
  const r = await w.fetch(new Request('https://x/p/a.png', { headers: { Range: `bytes=${a}-${b}` } }), env(len));
  if (a >= N) { assert.equal(r.status, 416); continue; }
  const e = Math.min(b, N - 1), got = new Uint8Array(await r.arrayBuffer());
  assert.equal(r.status, 206); assert.equal(r.headers.get('Content-Range'), `bytes ${a}-${e}/${N}`);
  assert.deepEqual(got, data.slice(a, e + 1));
}
console.log('worker : découpage OK');
