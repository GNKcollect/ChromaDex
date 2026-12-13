// Icônes de l'appli : symbole (livre blanc + étincelle orange) sur fond #1b1b1b
const {chromium}=require('playwright');const fs=require('fs');
const sym=fs.readFileSync('symbole-fond-sombre.svg','utf8');const vb=sym.match(/viewBox="([^"]+)"/)[1].split(' ').map(Number);const inner=sym.replace(/^<svg[^>]*>|<\/svg>$/g,'');
// tuile : taille S, rayon r (0 = carré plein), hauteur du symbole h
const tile=(S,r,h)=>{const k=h/vb[3],x=(S-vb[2]*k)/2,y=(S-vb[3]*k)/2;return `<svg xmlns="http://www.w3.org/2000/svg" width="${S}" height="${S}" viewBox="0 0 ${S} ${S}" shape-rendering="crispEdges"><rect width="${S}" height="${S}" rx="${r}" fill="#1b1b1b"/><g transform="translate(${x} ${y}) scale(${k}) translate(${-vb[0]} ${-vb[1]})">${inner}</g></svg>`};
const L=[['favicon.png',32,7,24],['icon-192.png',192,42,128],['icon-512.png',512,112,320],['icon-maskable-512.png',512,0,256],['apple-touch-icon.png',180,0,112]];
// docs/favicon.svg n'est plus écrit ici : favicon transparent qui suit le thème (voir README)
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1});
for(const [f,S,r,h] of L){await p.setViewportSize({width:S,height:S});await p.setContent(`<style>body{margin:0}</style>${tile(S,r,h)}`);await p.screenshot({path:'../../docs/'+f,omitBackground:true,clip:{x:0,y:0,width:S,height:S}})}
await b.close()})();
