// Pages HTML : compressées ici (voir plus bas).
// Cloudflare ne découpe pas les fichiers (requêtes « Range ») : ce petit programme renvoie
// seulement le morceau demandé des lots de sprites p/* (un sprite de 30 Ko au lieu d'un lot de 9 Mo).
export default {
  async fetch(req, env) {
    // Profil public prismadex.app/u/<adresse> : c'est la page de l'appli (elle passe en lecture seule toute seule).
    if (/^\/u\/[^/]+\/?$/.test(new URL(req.url).pathname)) req = new Request(new URL('/', req.url), req);
    const r = await env.ASSETS.fetch(req);
    // Pages HTML : « no-transform » (docs/_headers) empêche Cloudflare d'y ajouter son compteur de visites,
    // mais aussi de les compresser (1,1 Mo au lieu de ~250 Ko) : on les compresse donc ici.
    if (r.status === 200 && /text\/html/.test(r.headers.get('Content-Type') || '') && /gzip/.test(req.headers.get('Accept-Encoding') || '')) {
      const h = new Headers(r.headers);
      h.set('Content-Encoding', 'gzip'); h.delete('Content-Length'); h.append('Vary', 'Accept-Encoding');
      return new Response(req.method === 'HEAD' ? null : r.body.pipeThrough(new CompressionStream('gzip')), { status: 200, headers: h, encodeBody: 'manual' });
    }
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
