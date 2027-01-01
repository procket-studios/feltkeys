// Works out which finger plays each note of one hand. Fingers(notes, left) fills n.fg with 1 (thumb) to 5, or 0 where one hand cannot reach.
// notes: {t, d, m} in time order. beat: ticks in a beat. The reach of each pair of fingers follows Parncutt et al. (1997); the cheapest way through the piece wins.
function* FingersSteps(notes,left,beat=120){
 const KEEP=24,blk=m=>[1,3,6,8,10].includes(m%12),REST=[0,0,2,4,5,7];
 // semitones from finger a up to finger b: least and most possible, comfortable, relaxed
 const R={12:[-5,-3,1,5,8,10],13:[-4,-2,3,7,10,12],14:[-3,-1,5,9,12,14],15:[-1,1,7,10,13,15],23:[1,1,1,2,3,5],24:[1,1,3,4,5,7],25:[2,2,5,6,8,10],34:[1,1,1,2,2,4],35:[1,1,3,4,5,7],45:[1,1,1,2,3,5]};
 const reach=(a,b,d)=>{if(a>b){const x=a;a=b;b=x;d=-d}const[p,c,r,R1,C,P]=R[a*10+b],k=a===1?1:2;return(d<r?r-d:d>R1?d-R1:0)*k+(d<c?c-d:d>C?d-C:0)*2+(d<p?p-d:d>P?d-P:0)*8};
 const pos=n=>left?-n.m:n.m;
 // moments: notes struck together, lowest finger number first
 const G=[];for(const n of notes){const g=G.at(-1);if(g&&n.t-g.t<=3)g.n.push(n);else G.push({t:n.t,n:[n]})}
 const memo={};
 const ways=g=>{let ns=g.n.sort((a,b)=>pos(a)-pos(b)).filter((n,i,a)=>!i||n.m!==a[i-1].m);
  // more than a hand can hold: keep the notes within reach of the top one
  while(ns.length>1&&pos(ns.at(-1))-pos(ns[0])>17)ns=ns.slice(1);if(ns.length>5)ns=ns.slice(-5);g.p=ns;
  const key=ns.map(n=>n.m).join();if(memo[key])return memo[key];const out=[];
  const pick=(f,i)=>{if(i===ns.length){let c=0;for(let a=0;a<ns.length;a++){if(blk(ns[a].m))c+=f[a]===1?(ns.length<2?5:2.5):f[a]===5?1:0;if(f[a]===4)c+=.6;if(f[a]===5)c+=.3;for(let b=a+1;b<ns.length;b++)c+=reach(f[a],f[b],pos(ns[b])-pos(ns[a]))*(b===a+1?1:.5)*1.5}out.push({f:f.slice(),c});return}
   for(let x=(f[i-1]||0)+1;x<=5-(ns.length-1-i);x++){f[i]=x;pick(f,i+1)}f.length=i};
  pick([],0);out.sort((a,b)=>a.c-b.c);return memo[key]=out.slice(0,10)};
 // from one key to the next
 const move=(a,fa,b,fb,slow)=>{const d=pos(b)-pos(a);if(!d)return fa===fb?0:1.5*slow;
  let c;if(fa===fb)c=4+Math.min(18,Math.abs(d)*.6);
  else{const pass=(d>0)!==(fb>fa);c=pass&&(fa===1||fb===1)&&Math.abs(d)<4?3.5:(r=>20*r/(r+20))(reach(fa,fb,d));
   if(pass){ // one finger passes another: only ever with the thumb
    if(fa!==1&&fb!==1)c+=8;else{c+=1;const th=fa===1?a:b,ot=fa===1?b:a;if(blk(th.m))c+=blk(ot.m)?2:4;if((fa===1?fb:fa)===5)c+=5;if((fa===1?fb:fa)===2&&Math.abs(d)<3)c+=1}}
   else if(fa+fb===7&&fa>2&&fb>2)c+=.8;
   if(fa>2&&fb>2&&fa+fb>8)c+=.6}
  return c*slow+Math.min(26,Math.abs(d-(REST[fb]-REST[fa])))*.22*slow};
 let beam=[{c:0,up:null,g:null,f:[],held:[]}],done=0;
 for(const g of G){const W=ways(g),next=[];
  for(const s of beam){const P=s.g,held=s.held.filter(h=>h.n.t+h.n.d>g.t+12);let slow=1;if(P){const end=Math.max(...P.p.map(n=>n.t+n.d)),rest=g.t-Math.min(end,g.t),gap=g.t-P.t;slow=rest>=beat?.15:gap>beat*2?.5:rest>beat/4?.7:1}
   for(const w of W){let c=s.c+w.c;const B=g.p,f=w.f;
    if(P){let x=0;for(let i=0;i<P.p.length;i++)for(let j=0;j<B.length;j++)x+=move(P.p[i],s.f[i],B[j],f[j],slow);c+=x/Math.sqrt(P.p.length*B.length)/Math.max(1,Math.sqrt(Math.max(P.p.length,B.length))*.8)}
    // a key still held keeps its finger
    for(const h of held)for(let j=0;j<B.length;j++)if(h.n.m!==B[j].m)c+=h.f===f[j]?14:(pos(B[j])>pos(h.n))!==(f[j]>h.f)&&h.f!==1&&f[j]!==1?10:Math.min(10,reach(h.f,f[j],pos(B[j])-pos(h.n)));
    next.push({c,up:s,g,f,held})}}
  next.sort((a,b)=>a.c-b.c);
  // keep the best few, but never two that end the same way
  const seen=new Set;beam=[];for(const s of next){const k=s.f.join()+'|'+s.held.map(h=>h.f).join();if(seen.has(k))continue;seen.add(k);s.held=[...s.held.slice(-4),...g.p.map((n,i)=>({n,f:s.f[i]}))];beam.push(s);if(beam.length>=KEEP)break}
  if(++done%60===0)yield}
 for(const n of notes)n.fg=0;
 for(let s=beam[0];s?.g;s=s.up){s.g.p.forEach((n,i)=>n.fg=s.f[i]);
  for(const n of s.g.n)if(!n.fg)n.fg=s.g.p.find(q=>q.m===n.m)?.fg||0}}
const Fingers=(notes,left,beat)=>{for(const _ of FingersSteps(notes,left,beat));return notes.map(n=>n.fg)};
if(typeof module!=='undefined')module.exports={Fingers};
