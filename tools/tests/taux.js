/* Tests automatiques de PrismaDex (taux de shasse, nettoyage des données, lecture d'un .json).
   Lancer : cd docs && python3 -m http.server 8000   puis   node tools/tests/taux.js
   (Playwright déjà installé dans l'environnement cloud). Affiche « OK » ou la liste des écarts. */
const {chromium}=require('playwright');
(async()=>{
const b=await chromium.launch(),p=await b.newPage();
await p.addInitScript(()=>{for(const[k,v]of[['shinydex-psask','1'],['shinydex-welcome','1'],['shinydex-csask','1'],['shinydex-install','no'],['shinydex-seenv','9.9.9']])localStorage.setItem(k,v)});
await p.goto('http://localhost:8000/');await p.waitForTimeout(1500);
const bad=await p.evaluate(()=>{const E=[],R=(hm,g,sc,c,x)=>{const h={hm,games:[g],sc,n:0,ch:c||0};const v=Math.round(1/hOdds(h));if(Math.abs(v-x)>Math.max(1,x*.01))E.push(`${hm} / ${g}${sc?' + Charme':''}${c?' chaîne '+c:''} : 1/${v}, attendu 1/${x}`)};
 R('Rencontres aléatoires','Émeraude',0,0,8192);R('Rencontres aléatoires','X',1,0,1365);R('Œuf (méthode Masuda)','Platine',0,0,1638);R('Œuf (méthode Masuda)','Noir 2',1,0,1024);R('Œuf (méthode Masuda)','X',1,0,512);
 R('Raids Dynamax','Épée',1,0,4096);R('Raids Téracristal','Écarlate',1,0,4096);R('Œuf (parent shiny)','Cristal',0,0,64);R('Rencontres aléatoires','Diamant Étincelant',1,0,4096);R('Œuf (méthode Masuda)','Diamant Étincelant',1,0,512);
 R('Poké Radar','Diamant',0,40,200);R('Poké Radar','X',0,40,199);R('Pêche à la chaîne','X',0,20,100);R('Rencontres aléatoires','Légendes Arceus',1,0,1024);R('Aventures Dynamax','Épée',1,0,100);
 const Q=(h,x,t)=>{const v=Math.round(1/hOdds(h));if(Math.abs(v-x)>Math.max(1,x*.01))E.push(`${t} : 1/${v}, attendu 1/${x}`)};
 Q({hm:'Compteur de KO',games:['Épée'],n:500},3472,'KO 500');Q({hm:'Compteur de KO',games:['Épée'],sc:1,n:500},1288,'KO 500 + Charme');Q({hm:'Compteur de KO',games:['Bouclier'],n:0},4096,'KO 0');
 Q({hm:'Ultra-Brèche',games:['Ultra-Soleil'],sp:791,sc:1,uwd:5000,uwr:3},1365,'Ultra-Brèche légendaire');Q({hm:'Ultra-Brèche',games:['Ultra-Soleil'],sp:25,uwd:5000,uwr:3},3,'Ultra-Brèche 36 %');
 const c=clS({1:[{id:'a',game:'Émeraude',enc:'1e15',n:'x'},{id:'b',game:'Émeraude',enc:'12'}]});if(c[1][0].enc)E.push('clS garde enc=1e15');if(c[1][1].enc!=='12'&&c[1][1].enc!==12)E.push('clS perd enc=12');
 for(const t of ['{"name":"package.json"}','pas du json','[1,2]'])try{rsParse(t);E.push('rsParse accepte '+t)}catch(e){}
 try{rsParse(JSON.stringify({_app:'prismadex',_v:1,1:[{id:'a',game:'Émeraude'}]}))}catch(e){E.push('rsParse refuse un vrai export : '+e.message)}
 return E});
console.log(bad.length?bad.join('\n'):'OK');await b.close();process.exit(bad.length?1:0)})();
