// node tests/fingers.js : fingerings every pianist learns, then every piece: no finger on two keys at once, no impossible crossing inside a chord
const {Fingers}=require('../feltkeys/fingers.js'),fs=require('fs'),path=require('path'),root=path.join(__dirname,'../feltkeys');
const line=(ms,left,d=60)=>Fingers(ms.map((m,i)=>({t:i*d,d,m})),left).join('');
const chord=(ms,left)=>Fingers(ms.map(m=>({t:0,d:120,m})),left).join('');
const C=[60,62,64,65,67,69,71,72],up=[...C,74,76,77,79,81,83,84];let bad=0;
const is=(what,got,...want)=>{const ok=want.includes(got);if(!ok)bad++;console.log((ok?'ok   ':'FAIL ')+what,got,ok?'':'wanted '+want)};
is('five notes, right',line([60,62,64,65,67]),'12345');is('five notes, left',line([48,50,52,53,55],true),'54321');
is('C scale, right, one octave',line(C),'12312345');is('C scale, left, one octave',line(C.map(m=>m-12),true),'54321321');
is('C scale, right, two octaves',line(up),'123123412312345');is('C scale down, right',line([...C].reverse()),'54321321');
is('G scale, right',line([67,69,71,72,74,76,78,79]),'12312345');is('E flat scale from F, right',line([65,67,68,70,72,74,75,77]),'12312345','12341234','12341231');
is('C chord, right',chord([60,64,67]),'135');is('C chord, left',chord([48,52,55],true),'531');is('C first inversion, right',chord([64,67,72]),'125');is('octave, right',chord([60,72]),'15');
is('C arpeggio, right',line([60,64,67,72]),'1235');is('Alberti bass, left',line([48,55,52,55,48,55,52,55],true),'51315131','51215121');
is('repeated note',line([60,60,60,60]),...'12345'.split('').map(x=>x.repeat(4)));
is('D scale, right',line([62,64,66,67,69,71,73,74]),'12312345');is('F scale, right',line([65,67,69,70,72,74,76,77]),'12341234');is('B flat, black key thumb',String(line([70,72,74,75,77,79,81,82]))[0]!=='1'?'no thumb':'thumb','no thumb');is('wide left jump',line([36,60,64,36],true)[0],'5');is('Fur Elise opening',line([76,75,76,75,76,71,74,72,69],false,30).length+'','9');console.log('Fur Elise:',line([76,75,76,75,76,71,74,72,69],false,30))
global.PIECES=null;const SONGS=eval(fs.readFileSync(root+'/songs.js','utf8')+';SONGS');const packs={};global.window={PIECES:o=>Object.assign(packs,o)};global.PIECES=window.PIECES;
for(const f of fs.readdirSync(root+'/pieces'))(0,eval)(fs.readFileSync(root+'/pieces/'+f,'utf8'));
let n=0,none=0,twice=0,cross=0,worst=['',0],t0=Date.now();const only=process.argv[2];
SONGS.forEach((s,i)=>{if(!only&&i%8)return;const q={...s,...packs[s.id]};if(!q.n)return;let t=0;const H=[[],[]];for(let i=0;i<q.n.length;i+=3){t+=q.n[i];H[q.n[i+2]>>7].push({t,d:q.n[i+1],m:q.n[i+2]%128})}
 const t1=Date.now();for(const h of[0,1]){if(!H[h].length)continue;Fingers(H[h],!!h);const by={};for(const x of H[h]){n++;if(!x.fg)none++;else(by[x.t]??=[]).push(x)}
  for(const g of Object.values(by)){g.sort((a,b)=>a.m-b.m);for(let i=1;i<g.length;i++)if(g[i].m!==g[i-1].m){if(g[i].fg===g[i-1].fg)twice++;else if((g[i].fg>g[i-1].fg)===!!h)cross++}}}
 const ms=Date.now()-t1;if(ms>worst[1])worst=[s.id,ms]});
console.log({notes:n,without:none,twice,cross,seconds:(Date.now()-t0)/1000,slowest:worst.join(' ')+' ms'});if(twice||cross||none>n*.02)bad++;process.exit(bad?1:0);
