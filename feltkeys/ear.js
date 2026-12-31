// Feltkeys' ear: a small neural network that hears which piano keys were just struck (88 chances every 32 ms).
// Trained for this app on real piano recordings (MAESTRO, CC BY-NC-SA 4.0) with room echo, noise and quiet phones mixed in.
// Expects 16 kHz sound in blocks of 512. ear-w.js holds the weights (EARW) and the compiled network (EARB, from ear.c).
function Ear(){const NF=4096,HOP=512,NB=300,SR=16000,bin=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),x=new WebAssembly.Instance(new WebAssembly.Module(bin(EARB))).exports,mem=x.memory.buffer,w=new Float32Array(bin(EARW).buffer);new Float32Array(mem,x.weights(),w.length).set(w);
 const win=(n,fall)=>{const r=n-fall,w=Float64Array.from({length:n},(_,i)=>i<r?Math.sin(Math.PI/2*(i+.5)/r)**2:Math.cos(Math.PI/2*(i-r+.5)/fall)**2),s=w.reduce((x,y)=>x+y);return w.map(x=>x/s)},w1=win(4096,512),w2=win(1024,256);
 // triangles on a scale of three steps per semitone
 const FB=Array.from({length:NB},(_,i)=>{const f=440*2**((21+(i-1)/3-69)/12),w=Math.max(SR/NF,f*(2**(1/36)-1)),r=[];let s=0;for(let b=Math.max(0,Math.floor((f-w)*NF/SR));b<=NF/2&&b*SR/NF<f+w;b++){const t=1-Math.abs(b*SR/NF-f)/w;if(t>0){r.push(b,t);s+=t}}for(let j=1;j<r.length;j+=2)r[j]/=s;return r});
 const IDX=new Int32Array(mem,x.index(),88*45);[.5,1,1.5,2,3,4,5,6,8].forEach((h,k)=>{for(let n=0;n<88;n++)for(let q=0;q<5;q++){const b=1+3*n+Math.round(36*Math.log2(h))+q-2;IDX[n*45+k*5+q]=b<0||b>=NB?NB:b}});
 const cos=new Float64Array(NF/2),sin=new Float64Array(NF/2),rev=new Uint16Array(NF);for(let i=0;i<NF/2;i++){cos[i]=Math.cos(2*Math.PI*i/NF);sin[i]=-Math.sin(2*Math.PI*i/NF)}for(let i=0;i<NF;i++)rev[i]=rev[i>>1]>>1|(i&1?NF>>1:0);
 const re=new Float64Array(NF),im=new Float64Array(NF),buf=new Float32Array(NF),X=new Float32Array(mem,x.input(),(NB+1)*2),raw=new Float32Array(mem,x.output(),88);let ema=null,clock=0;
 // both windows go through one transform, as its real and imaginary halves
 function spec(){for(let i=0;i<NF;i++){re[rev[i]]=buf[i]*w1[i];im[rev[i]]=i<3072?0:buf[i]*w2[i-3072]}
  for(let s=2;s<=NF;s*=2){const H=s/2,st=NF/s;for(let i=0;i<NF;i+=s)for(let j=0;j<H;j++){const c=cos[j*st],d=sin[j*st],p=i+j,q=p+H,x=re[q]*c-im[q]*d,y=re[q]*d+im[q]*c;re[q]=re[p]-x;im[q]=im[p]-y;re[p]+=x;im[p]+=y}}
  let m=0;for(let i=0;i<NB;i++){let x=0,y=0;const r=FB[i];for(let j=0;j<r.length;j+=2){const b=r[j],c=(NF-b)%NF;x+=r[j+1]*Math.hypot(re[b]+re[c],im[b]-im[c])/2;y+=r[j+1]*Math.hypot(im[b]+im[c],re[c]-re[b])/2}m+=(X[i*2]=Math.log(x+1e-7))+(X[i*2+1]=Math.log(y+1e-7))}
  m/=NB*2;ema=ema===null?m:ema+.03*(m-ema);for(let i=0;i<NB*2;i++)X[i]=(X[i]-ema)/2}
 return block=>{buf.copyWithin(0,HOP);buf.set(block,NF-HOP);spec();x.run(clock++);return raw.map(y=>1/(1+Math.exp(-y)))}}
