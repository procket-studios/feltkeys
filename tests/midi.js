// node tests/midi.js feltkeys : needs playwright-core and Chrome. A person plays over MIDI: hands a little apart, fast passages, keys repeated. Every move must register, and a chord played one key at a time must not.
const {chromium}=require('playwright-core'),http=require('http'),fs=require('fs'),path=require('path');const root=process.argv[2],T={html:'text/html',js:'text/javascript'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/,'/index.html'));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':T[f.split('.').pop()]||'application/octet-stream'});r.end(b)})}).listen(0,'127.0.0.1');
(async()=>{await new Promise(r=>srv.once('listening',r));const b=await chromium.launch({channel:'chrome'}),p=await b.newPage();p.on('pageerror',e=>{console.log('PAGE ERROR',e.message);process.exitCode=1});
await p.addInitScript(()=>{window.clock=1000;performance.now=()=>clock;let f;window.requestAnimationFrame=c=>{f=c;return 1};window.paint=()=>{const c=f;f=null;c&&c(clock)}});
await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction(()=>window.__t&&__t.st.S,null,{polling:100});
const R=await p.evaluate(async()=>{let seed=5;const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648,out=[];
 for(const id of['l5','elise','noct92','moon1','turca','gym','carol1','preludec','clair','a_liszt_mephisto_waltz'])for(const spread of[30,80]){await __t.load(id,true);document.querySelector('#mode [data-v=learn]').click();document.querySelector('#hand [data-v=B]').click();__t.go();paint();
  const st=__t.st.steps,tps=__t.st.S.bpm*2,ev=[];let at=1500,moves=Math.min(st.length,400);
  // as fast as written, but never more than about 14 moves a second
  for(let i=0;i<moves;i++){const s=st[i],lo=Math.min(...s.n.map(n=>n.t));for(const n of s.n)ev.push([at+(n.t-lo)/tps*1000+(rnd()-.5)*spread,n.m]);const long=Math.max(...s.n.map(n=>n.t-lo))/tps*1000;at+=Math.max(70,long+50,st[i+1]?(st[i+1].t-s.t)/tps*1000:0)}
  ev.sort((a,b)=>a[0]-b[0]);const t0=clock;let k=0;while(k<ev.length){clock+=16;paint();while(k<ev.length&&ev[k][0]+t0<=clock)feltMidi(ev[k++][1],80)}
  out.push({id,spread,moves,registered:__t.st.si,wrong:st.slice(0,moves).filter(s=>s.bad).length})}
 // one key at a time, 0.5 s apart, five rounds
 await __t.load('l5',true);document.querySelector('#mode [data-v=learn]').click();__t.go();paint();while(__t.st.steps[__t.st.si].n.length<2)feltMidi(__t.st.steps[__t.st.si].n[0].m,80);const i=__t.st.si;for(let r=0;r<5;r++)for(const n of __t.st.steps[i].n){feltMidi(n.m,80);for(let j=0;j<32;j++){clock+=16;paint()}}
 const kept=__t.st.si!==i,left=__t.st.steps[i].n.filter(n=>n.hit).length;for(const n of __t.st.steps[i].n)feltMidi(n.m,80);return{out,kept,left,then:__t.st.si===i+1}});
console.table(R.out);const bad=R.out.filter(x=>x.registered!==x.moves);console.log(bad.length?'FAIL some notes did not register':'ok   every move registered');console.log((!R.kept&&!R.left?'ok  ':'FAIL')+' a chord played one key at a time does not count, and nothing is kept');console.log((R.then?'ok  ':'FAIL')+' the same chord played together counts');if(bad.length||R.kept||R.left||!R.then)process.exitCode=1;await b.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
