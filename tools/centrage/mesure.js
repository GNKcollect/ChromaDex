// Mesure le vide à gauche et à droite de chaque sprite fixe (p/u.png) et écrit la table SXO de index.html.
// Usage : (cd docs && python3 -m http.server 8000) puis  node tools/centrage/mesure.js > sxo.json
// et remplacer « const SXO=… ; » dans docs/index.html par le contenu de sxo.json.
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('http://localhost:8000/');await p.waitForTimeout(3000);
const T=await p.evaluate(async()=>{const T={},cv=document.createElement('canvas'),x=cv.getContext('2d',{willReadFrequently:true});
for(const g of Object.keys(M))for(let i=0;i<M[g].length;i++){const j=M[g][i];if(!j)continue;const im=new Image();im.src=uU(j);await im.decode().catch(()=>{});
 const w=im.naturalWidth,h=im.naturalHeight;if(!w)continue;cv.width=w;cv.height=h;x.drawImage(im,0,0);const d=x.getImageData(0,0,w,h).data;let l=w,r=-1;
 for(let y=0;y<h;y++)for(let X=0;X<w;X++)if(d[(y*w+X)*4+3]>20){if(X<l)l=X;if(X>r)r=X}
 const v=l-(w-1-r);if(r>=0&&Math.abs(v)>=2)(T[g]=T[g]||{})[i+1]=v}return T});
console.log(JSON.stringify(T));await b.close()})();
