// node tests/skip.js feltkeys [v]: needs playwright-core and Chrome; a pretend learner plays pieces to the real listening model, reacting to the app like a person.
// Counts moves passed without being played, how often a correct move had to be played again, and the biggest jump on screen.
const {chromium}=require('playwright-core'),http=require('http'),fs=require('fs'),path=require('path');
const [root,V]=process.argv.slice(2);const T={html:'text/html',js:'text/javascript'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/,'/index.html'));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':T[f.split('.').pop()]||'application/octet-stream'});r.end(b)})}).listen(0,'127.0.0.1');
const KINDS=['right','fast','pedal','faint','talk','partial','back','noodle','stops','oneByOne'],PIECES=['l3','l5','elise','noct92','prel4','moon1','carol1','gym'];
(async()=>{await new Promise(r=>srv.once('listening',r));const b=await chromium.launch({channel:'chrome'}),R={};
const one=async kind=>{const p=await b.newPage();p.on('pageerror',e=>{console.log('PAGE ERROR',e.message);process.exitCode=1});
 await p.addInitScript(()=>{window.clock=1000;performance.now=()=>clock;let f;window.requestAnimationFrame=c=>{f=c;return 1};window.paint=()=>{const c=f;f=null;c&&c(clock)}});
 await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction(()=>window.__t&&__t.st.S&&Object.keys(__t.smp).length>=29,null,{timeout:30000,polling:100});
 for(const id of PIECES){const r=await p.evaluate(async([id,kind])=>{
  let seed=11;const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648,SR=16000;
  await __t.load(id,true);document.querySelector('#mode [data-v=learn]').click();document.querySelector('#hand [data-v=B]').click();__t.go();paint();
  const steps=__t.st.steps,LAST=Math.min(steps.length-1,22),F=10,tps=__t.st.S.bpm*2*.7;
  const cache=window.notes??={};const note=async m=>{if(cache[m])return cache[m];const ac=new OfflineAudioContext(1,SR*4,SR),c=[0,1,-1,2,-2].find(c=>__t.smp[m+c]),o=ac.createBufferSource(),cv=ac.createConvolver(),w=ac.createGain(),ir=ac.createBuffer(1,SR*.6,SR),d=ir.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*Math.exp(-i/SR*8);cv.buffer=ir;w.gain.value=.25;o.buffer=__t.smp[m+c];o.playbackRate.value=2**(-c/12);o.connect(ac.destination);o.connect(cv);cv.connect(w);w.connect(ac.destination);o.start();return cache[m]=(await ac.startRendering()).getChannelData(0)};
  for(const s of steps.slice(0,LAST+3))for(const n of s.n)for(const k of kind==='noodle'?[-2,-1,0,1,2]:[0])await note(n.m+k);
  const ear=Ear(),voices=[],log=[],loud=kind==='faint'?.25:1;let t=0,next=1.5,tries=0,at=-1,last=0,skipped=0,partly=0,again=0,jump=0,left=kind==='back'?8:5,ph=0;const W=[],stuck=[];
  const hit=(ms,len)=>{for(const m of ms){voices.push({b:cache[m],i:-(rnd()*.02*SR|0),v:(.35+rnd()*.55)*loud,off:len*SR,g:1});log.push([t,m])}};
  const played=m=>log.some(e=>e[1]===m&&t-e[0]<(kind==='oneByOne'?.6:8));const faulty=['partial','back','noodle','stops','oneByOne'].includes(kind);let wait=0,done=false,one=0;
  for(let k=0;k<2600&&!done;k++){t=k*.032;clock+=32;const si=__t.st.si;
   if(t>=next){const s=steps[Math.min(si,LAST)];if(si>LAST){done=true}
    else if(faulty&&si>=F){
     // the learner goes wrong here and must not be let through
     if(left--<=0)done=true;
     else if(kind==='stops')next=t+1.6;
     else if(kind==='partial'){let q=s.n.map(n=>n.m);if(q.length<2){left++;hit(q,.6);next=t+.9;if(si>LAST-2)done=true}else{hit(q.slice(0,-1),.8);next=t+1}}
     // the right keys, but one after another: nothing is kept, so a chord never passes
     else if(kind==='oneByOne'){const q=s.n.map(n=>n.m);if(q.length<2){left++;hit(q,.6);next=t+.9;if(si>LAST-2)done=true}else{hit([q[(one++)%q.length]],.5);next=t+.65;left+=.7}}
     else if(kind==='back'){const q=steps[F-8+left%4];hit(q.n.map(n=>n.m),.6);next=t+.55}
     else{const ms=s.n.map(n=>n.m);hit(ms.map(m=>m+[-2,-1,1,2][rnd()*4|0]).filter(m=>!ms.includes(m)),.5);next=t+.7}
    }else{if(si===at){tries++;if(tries>1)again++;if(tries>7){stuck.push(at);done=true}}else{at=si;tries=1}
     const len=kind==='pedal'?3:Math.min(3,Math.max(.25,Math.max(...s.n.map(n=>n.d))/tps));hit(s.n.map(n=>n.m),len);const gap=steps[si+1]?(steps[si+1].t-s.t)/tps:1;
     // wait for the app to move on, then play the next; play again after a second of nothing
     wait=t;next=1e9;window.gap=Math.max(.15,gap*(kind==='fast'?.45:1))}}
   if(next===1e9){if(__t.st.si!==at){if(t-wait>=window.gap)next=t}else if(t-wait>1.1)next=t}
   const x=new Float32Array(512);for(const v of voices){for(let j=0;j<512;j++,v.i++){if(v.i<0)continue;if(v.i>v.off)v.g*=.9995;x[j]+=(v.b[v.i]||0)*v.v*v.g}}for(let j=voices.length;j--;)if(voices[j].i>SR*4||voices[j].g<.001)voices.splice(j,1);
   for(let j=0;j<512;j++){const s=t+j/SR;let n=(rnd()-.5)*.004;if(kind==='talk'){const f=130+40*Math.sin(s*2.1)+25*Math.sin(s*7);ph+=f/SR;if(Math.sin(s*9)>-.3&&Math.sin(s*1.3)>-.2)for(let h=1;h<9;h++)n+=.02*Math.sin(6.2832*ph*h)/h}x[j]+=n}
   const was=__t.st.pos;if(__t.st.on)__t.hear(ear(x));paint();jump=Math.max(jump,(__t.st.pos-was)/120);const s2=__t.st.si;
   for(let q=last;q<s2;q++){const st=steps[q],miss=st.n.filter(n=>!played(n.m));if(miss.length){if(miss.length===st.n.length)skipped++;else partly++;W.push(`step ${q} [${st.n.map(n=>n.m)}] not played ${miss.map(n=>n.m)}`)}}last=s2}
  return{skipped,partly,again,stuck:stuck.length,moves:Math.min(last,LAST+1),jump,W,where:stuck.map(q=>`step ${q} [${steps[q].n.map(n=>n.m)}]`)}},[id,kind]);
  const a=R[kind]??={skipped:0,partly:0,again:0,stuck:0,moves:0,jump:0};for(const k of['skipped','partly','again','stuck','moves'])a[k]+=r[k];a.jump=Math.max(a.jump,r.jump);if(V&&(r.W.length||r.stuck))console.log(kind,id,r.W.slice(0,6).join(' | '),r.stuck?'STUCK '+r.where:'')}await p.close()};
await Promise.all(KINDS.map(one));console.log('learner   | moves | not played at all | partly played | played again | stuck | biggest jump, beats');
let bad=0;for(const k of KINDS){const a=R[k];bad+=a.skipped+a.partly;console.log(`${k.padEnd(9)} | ${String(a.moves).padEnd(5)} | ${String(a.skipped).padEnd(17)} | ${String(a.partly).padEnd(13)} | ${String(a.again).padEnd(12)} | ${String(a.stuck).padEnd(5)} | ${a.jump.toFixed(2)}`)}console.log('moves passed without being fully played:',bad);await b.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
