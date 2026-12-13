// Cloudflare ne découpe pas les fichiers (requêtes « Range ») : ce petit programme renvoie
// seulement le morceau demandé des lots de sprites p/* (un sprite de 30 Ko au lieu d'un lot de 9 Mo).
export default {
  async fetch(req, env) {
    const r = await env.ASSETS.fetch(req);
    const m = /^bytes=(\d+)-(\d+)$/.exec(req.headers.get('Range') || '');
    if (!m || r.status !== 200 || req.method !== 'GET') return r;
    const b = await r.arrayBuffer(), a = +m[1], e = Math.min(+m[2], b.byteLength - 1);
    if (a > e) return new Response(null, { status: 416, headers: { 'Content-Range': 'bytes */' + b.byteLength } });
    const h = new Headers(r.headers);
    h.set('Content-Range', 'bytes ' + a + '-' + e + '/' + b.byteLength);
    h.delete('Content-Length');
    return new Response(b.slice(a, e + 1), { status: 206, headers: h });
  }
};
