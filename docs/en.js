/* PrismaDex en anglais : traduit à l'affichage tous les textes de la page (chargé seulement si la langue est l'anglais, après en-data.js).
   Les données restent en français (captures, Drive, export) : seul ce qui est affiché change. Mode d'emploi : tools/i18n/README.md */
(function(){
var SB=/[.!?…](?<!(?:^|[\s(+−])(?:Att|Déf|Mr|Niv|Lv|Préc|Puiss|Gén|ex|Exp|Spé|Sp|Min|Max|n°)\.)\s+[A-ZÀ-ÝÉ0-9«(]/,EX=new Map(),G=new Map(),PAT=[],GEN=[],MISS=new Set(),OUT=new Set(),k;
function rx(s){return s.replace(/[.*+?^$()|[\]\\{}]/g,'\\$&')}
for(k in I18N.g){EX.set(k,I18N.g[k]);G.set(I18N.g[k],k)}
for(k in I18N.t){if(k.indexOf('{}')<0){EX.set(k,I18N.t[k]);continue}
  var pa=k.split('{}'),e={re:new RegExp('^'+pa.map(rx).join('(.*?)')+'$'),n:k.replace(/\{\}/g,'').length,r:I18N.t[k],pre:pa[0]};e.ms=SB.test(k);(e.pre?PAT:GEN).push(e)}
PAT.sort(function(a,b){return b.pre.length-a.pre.length||b.n-a.n});GEN.sort(function(a,b){return b.n-a.n});
// Partie variable {} : traduite à son tour (phrase, liste…). Motif très court (« {} : {} », « {} ({}) ») : seulement si tout se traduit, sinon il couperait une phrase au hasard
function sub(r,g,strict){var i=0,bad=0,o=r.replace(/\{(\d?)\}/g,function(_,n){var v=g[n?+n:i++];if(v==null)return '';var w=v.trim();if(!w)return v;var t=T2(w,0);
  if(t==null){if(/[a-zà-ÿ]{3}/i.test(w)&&!G.has(w)&&!OUT.has(w)){bad=1;if(!strict)MISS.add(w)}t=w}return v.replace(w,function(){return t})});return strict&&bad?null:o}
function T(k){if(!/[A-Za-zÀ-ÿ]/.test(k))return k;var e=EX.get(k),m,i,x,ms=SB.test(k);if(e!=null)return e;// texte de plusieurs phrases : seulement les motifs de plusieurs phrases (sinon découpé en phrases)
  for(i=0;i<PAT.length;i++)if((!ms||PAT[i].ms)&&k.startsWith(PAT[i].pre)&&(m=PAT[i].re.exec(k))&&(x=sub(PAT[i].r,m.slice(1),PAT[i].n<5))!=null)return x;
  for(i=0;i<GEN.length;i++)if((!ms||GEN[i].ms)&&(m=GEN[i].re.exec(k))&&(x=sub(GEN[i].r,m.slice(1),GEN[i].n<5))!=null)return x;
  return null}
// Pas trouvé en entier : phrase par phrase, puis morceaux de liste (« Cristal · Rubis », « Or / Argent ») ; les morceaux inconnus restent tels quels
var SP=[/(?<=[.!?…])(?<!(?:^|[\s(+−])(?:Att|Déf|Mr|Niv|Lv|Préc|Puiss|Gén|ex|Exp|Spé|Sp|Min|Max|n°)\.)\s+(?=[A-ZÀ-ÝÉ0-9«(])/,/( · )/,/(, )/,/( \/ )/];
function T2(k,d){var e=T(k);if(e!=null||d>=SP.length)return e;
  var p=k.split(SP[d]);if(p.length<2)return T2(k,d+1);var ok=0,r=p.map(function(x,i){if(d&&i%2)return x;var t=T2(x,d+1);if(t!=null){ok++;return t}if(/[a-zà-ÿ]{3}/i.test(x)&&!G.has(x)&&!OUT.has(x))MISS.add(x);return x});
  return ok?r.join(d?'':' '):null}
// Typographie anglaise : pas d’espace avant : ; ! ? ni avant %
function ty(s){return s.replace(/(^|\S)[ \u00a0\u202f]+([:;!?])(?=\s|$)/g,'$1$2').replace(/(\d)[ \u00a0\u202f]%/g,'$1%')}
function tr(s){var k=s.replace(/[\u00a0\u202f]/g,' ').replace(/\s+/g,' ').trim();if(k.length<2||OUT.has(k))return s;var e=T2(k,0);
  if(e==null){if(!G.has(k))MISS.add(k);return s}
  if(e!==k)OUT.add(e);
  if(/[’']$/.test(k)&&!/\s$/.test(e))e+=' ';// « l’ » collé au mot suivant en français
  return s.match(/^\s*/)[0]+e+s.match(/\s*$/)[0]}
var A=['title','placeholder','aria-label','alt'],SK=/^(SCRIPT|STYLE|TEXTAREA|NOSCRIPT)$/;
function walk(n){var t,v,i;
  if(n.nodeType===3){var p=n.parentNode;if(!p||p.nodeType!==1||SK.test(p.nodeName)||p.isContentEditable)return;v=n.nodeValue;t=ty(tr(v));if(t!==v){if(p.nodeName==='OPTION'&&!p.hasAttribute('value')&&!(p.parentNode&&p.parentNode.nodeName==='DATALIST'))p.setAttribute('value',p.value);n.nodeValue=t}return}// option sans value : sa valeur (enregistrée) reste en français
  if(n.nodeType!==1||(SK.test(n.nodeName)&&n.nodeName!=='TEXTAREA'))return;
  for(i=0;i<A.length;i++)if((v=n.getAttribute(A[i]))&&(t=tr(v))!==v)n.setAttribute(A[i],t);
  if(n.nodeName==='TEXTAREA')return;// son texte = saisie de l'utilisateur, seul le placeholder est traduit
  if(n.nodeName==='OPTION'&&n.parentNode&&n.parentNode.nodeName==='DATALIST'&&(v=n.value)&&(t=tr(v))!==v)n.value=t;// listes de saisie : la valeur est le texte affiché
  if(n.nodeName==='INPUT'&&n.hasAttribute('data-acl')&&(v=n.value)&&(t=tr(v))!==v)n.value=t;
  for(var c=n.firstChild;c;c=c.nextSibling)walk(c)}
new MutationObserver(function(ms){for(var i=0;i<ms.length;i++){var m=ms[i];if(m.type==='childList')for(var j=0;j<m.addedNodes.length;j++)walk(m.addedNodes[j]);else walk(m.target)}})
  .observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:A});
// Textes dessinés (images de partage) et fenêtre de saisie
var C=CanvasRenderingContext2D.prototype,fT=C.fillText,sT=C.strokeText,mT=C.measureText;
C.fillText=function(s){arguments[0]=tr(String(s));return fT.apply(this,arguments)};
C.strokeText=function(s){arguments[0]=tr(String(s));return sT.apply(this,arguments)};
C.measureText=function(s){return mT.call(this,tr(String(s)))};
var pr=window.prompt;window.prompt=function(m,d){return pr.call(window,tr(String(m)),d)};
I18N.tr=tr;I18N.miss=MISS;
I18N.back=function(v){return G.has(v)?G.get(v):v};// nom anglais d'un terme du jeu → nom français enregistré
})();
