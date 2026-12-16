// Extrait des tables de docs/index.html en JSON : node dump.js NOM1 NOM2 … > tables.json
const s=require('fs').readFileSync(__dirname+'/../../docs/index.html','utf8');
function grab(n){const re=new RegExp('(?:(?:const|let|var) |,)'+n+'=([\\[{])');const m=re.exec(s);if(!m)return undefined;const i=m.index+m[0].length-1;let d=0,j=i,q=null;
 for(;j<s.length;j++){const c=s[j];if(q){if(c==='\\'){j++;continue}if(c===q)q=null;continue}if(c==='"'||c==="'"||c==='`'){q=c;continue}if(c==='['||c==='{')d++;else if(c===']'||c==='}'){d--;if(!d)break}}
 return eval('('+s.slice(i,j+1)+')')}
// LS et LSF sont dans docs/d/attaques-….json (voir tools/attaques/split_ls.py)
const atf=/const ATF='([^']+)'/.exec(s),AT=atf?JSON.parse(require('fs').readFileSync(__dirname+'/../../docs/'+atf[1],'utf8')):{};
const o={};for(const n of process.argv.slice(2))o[n]=(n==='LS'||n==='LSF')&&atf?AT[n]:grab(n);console.log(JSON.stringify(o));
