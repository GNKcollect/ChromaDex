// Pages HTML : compressées ici (voir plus bas).
// Cloudflare ne découpe pas les fichiers (requêtes « Range ») : ce petit programme renvoie
// seulement le morceau demandé des lots de sprites p/* (un sprite de 30 Ko au lieu d'un lot de 9 Mo).
export default {
  async fetch(req, env) {
    // Profil public prismadex.app/u/<adresse> : c'est la page de l'appli (elle passe en lecture seule toute seule).
    if (/^\/u\/[^/]+\/?$/.test(new URL(req.url).pathname)) req = new Request(new URL('/', req.url), req);
    // Compteur pour OBS prismadex.app/obs/<clé> : la page de l'appli aussi (elle n'affiche alors que le compteur).
    if (/^\/obs\/[^/]+\/?$/.test(new URL(req.url).pathname)) req = new Request(new URL('/', req.url), req);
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
    const n = +(r.headers.get('Content-Length') || 0), a = +m[1];
    if (!n) { // taille inconnue : on lit tout (ancienne méthode)
      const b = await r.arrayBuffer(), e = Math.min(+m[2], b.byteLength - 1);
      return part(r, a <= e ? b.slice(a, e + 1) : null, a, e, b.byteLength);
    }
    const e = Math.min(+m[2], n - 1);
    if (a > e) { r.body.cancel(); return part(r, null, a, e, n); }
    // lecture au fil de l'eau : on s'arrête dès que le morceau voulu est passé (un lot fait jusqu'à 9 Mo)
    const out = new Uint8Array(e - a + 1), rd = r.body.getReader();
    let pos = 0, got = 0;
    while (got < out.length) {
      const { done, value } = await rd.read(); if (done) break;
      const s = Math.max(a - pos, 0), t = Math.min(value.length, e + 1 - pos);
      if (t > s) { out.set(value.subarray(s, t), got); got += t - s; }
      pos += value.length;
    }
    rd.cancel().catch(() => {});
    return part(r, got === out.length ? out : out.subarray(0, got), a, a + got - 1, n);
  }
};

// Réponse 206 (morceau) ou 416 (morceau hors du fichier).
function part(r, body, a, e, total) {
  if (!body) return new Response(null, { status: 416, headers: { 'Content-Range': 'bytes */' + total } });
  const h = new Headers(r.headers);
  h.set('Content-Range', 'bytes ' + a + '-' + e + '/' + total);
  h.delete('Content-Length');
  return new Response(body, { status: 206, headers: h });
}
