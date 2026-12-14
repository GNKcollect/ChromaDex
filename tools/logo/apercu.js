// Image d'aperçu des liens partagés (docs/og.png, 1200×630). Serveur local obligatoire pour la police : cd docs && python3 -m http.server 8771, puis node tools/logo/apercu.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});
const svg=fs.readFileSync(__dirname+'/prismadex-fond-sombre.svg','utf8').replace(/<\?xml[^>]*>/,'');

await p.setContent(`<html><head><link rel="stylesheet" href="http://localhost:8771/fonts/fonts.css"><style>body{margin:0;width:1200px;height:630px;background-color:#1b1b1b;background-image:radial-gradient(600px 400px at 15% 20%,rgba(255,138,31,.22),transparent 70%),radial-gradient(500px 400px at 90% 85%,rgba(255,80,40,.14),transparent 70%);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#f2f2f2;font-family:'Bricolage Grotesque',sans-serif}
svg{width:900px;height:auto}p{margin:34px 0 0;font-size:40px;font-weight:600}small{margin-top:14px;font-size:28px;color:#a8a8a8}</style></head><body>${svg}<p>Ton Pokédex <span style="color:#ff9a3d">shiny</span> · 1re à 5e génération</p><small>Shasses, compteur, détection auto, import de sauvegardes · gratuit</small></body></html>`);
await p.waitForTimeout(800);await p.screenshot({path:__dirname+'/../../docs/og.png'});await b.close()})();
