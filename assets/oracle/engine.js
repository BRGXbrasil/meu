/* Independent symbolic rules; no integration with The Pattern or SAL services. */
(function(root){
'use strict';
function date(s){const d=new Date(s+'T00:00:00Z');if(!/^\d{4}-\d{2}-\d{2}$/.test(s)||!Number.isFinite(d.getTime())||d.toISOString().slice(0,10)!==s)throw Error('Data inválida');return d;}
function reduce(n){while(n>9)n=String(n).split('').reduce((a,x)=>a+Number(x),0);return n;}
function cycles(day,birth){const d=date(day),b=date(birth);const year=reduce(b.getUTCDate()+b.getUTCMonth()+1+reduce(d.getUTCFullYear()));const month=reduce(year+d.getUTCMonth()+1);return{year,month,day:reduce(month+d.getUTCDate())};}
const themes={pausa:['pausa','descanso','repouso','quietude','recuo'],acao:['ação','iniciativa','agir','movimento'],vinculos:['conexão','vínculos','afeto','troca','reciprocidade'],estrutura:['estrutura','limite','limites','organização','disciplina'],mudanca:['mudança','transformação','renovação','ciclo']};
function compare(sources){const grouped={};for(const s of sources){for(const [theme,words] of Object.entries(themes)){const tokens=s.text.toLowerCase().match(/[\p{L}]+/gu)||[];if(words.some(w=>tokens.includes(w))){grouped[theme]??=new Set();grouped[theme].add(s.name);}}}return{common:Object.entries(grouped).filter(([,v])=>v.size>1).map(([theme,v])=>({theme,sources:[...v]})),tension:!!(grouped.pausa&&grouped.acao),method:'Agrupamento editorial de temas, não confirmação independente ou previsão.'};}
function read(s,k){try{return JSON.parse(s.getItem(k)||'{}')||{};}catch{return{};}}
function entries(s){const all=new Map();for(const [id,r] of Object.entries(read(s,'oracle-readings'))){if(r&&r.date)all.set(r.date+':'+(r._modo||'leitura'),{...r,_modo:r._modo||'leitura'});}for(const [id,r] of Object.entries(read(s,'oracle-readings-v2'))){if(r&&r.date)all.set(id,r);}return [...all.entries()].filter(([,r])=>!r.deleted).sort(([a],[b])=>b.localeCompare(a));}
function get(s,d,m){return entries(s).find(([id])=>id===d+':'+m)?.[1]||null;}
function save(s,r){const all=read(s,'oracle-readings-v2');all[r.date+':'+r._modo]=r;s.setItem('oracle-readings-v2',JSON.stringify(all));}
const E={cycles,compare,entries,get,save,date};root.MeuOracle=E;if(typeof module!=='undefined')module.exports=E;
})(globalThis);
