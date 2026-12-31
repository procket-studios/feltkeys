// The network half of ear.js, compiled to WebAssembly (build: see build-ear.sh). Layout of W follows exp.py.
#define C 80
#define N 88
#define NB 300
static float W[(90+1+N)*C+2*((4*C+1+25+C+1+N)*C)+C+1],X[(NB+1)*2],H[2][7][N*C],h[N*C],t[N*C],out[N];static int IDX[N*45];
float*weights(){return W;}float*input(){return X;}int*index(){return IDX;}float*output(){return out;}
static inline void axpy(float*restrict y,const float*restrict x,float a){for(int c=0;c<C;c++)y[c]+=a*x[c];}
void run(int clock){
  const float*w=W,*a=w,*ab=a+90*C,*ap=ab+C;w=ap+N*C;
  for(int n=0;n<N;n++){float*o=h+n*C;for(int c=0;c<C;c++)o[c]=ab[c]+ap[n*C+c];
    for(int j=0;j<45;j++){const float*x=X+IDX[n*45+j]*2;axpy(o,a+j*2*C,x[0]);axpy(o,a+(j*2+1)*C,x[1]);}
    for(int c=0;c<C;c++)o[c]=o[c]>0?o[c]:0;}
  for(int l=0;l<2;l++){int D=l+1,R=3*D+1;const float*T=w,*tb=T+4*C*C,*d=tb+C,*p=d+25*C,*pb=p+C*C,*q=pb+C;w=q+N*C;
    float*k=H[l][clock%R];for(int i=0;i<N*C;i++)k[i]=h[i];
    for(int n=0;n<N;n++){float*o=t+n*C;for(int c=0;c<C;c++)o[c]=tb[c];
      for(int j=0;j<4;j++){const float*z=H[l][(clock+R*9-j*D)%R]+n*C;for(int i=0;i<C;i++)if(z[i]!=0)axpy(o,T+(j*C+i)*C,z[i]);}
      for(int c=0;c<C;c++)o[c]=o[c]>0?o[c]:0;}
    for(int n=0;n<N;n++){float u[C]={0},y[C];for(int k=0;k<25;k++){int m=n+k-12;if(m>=0&&m<N)for(int c=0;c<C;c++)u[c]+=t[m*C+c]*d[k*C+c];}
      for(int c=0;c<C;c++)y[c]=pb[c]+q[n*C+c];for(int i=0;i<C;i++)axpy(y,p+i*C,u[i]);
      for(int c=0;c<C;c++)h[n*C+c]+=t[n*C+c]+(y[c]>0?y[c]:0);}}
  for(int n=0;n<N;n++){float y=w[C];for(int c=0;c<C;c++)y+=h[n*C+c]*w[c];out[n]=y;}}
void*memset(void*s,int v,unsigned long n){char*p=s;while(n--)*p++=v;return s;}
void*memcpy(void*d,const void*s,unsigned long n){char*a=d;const char*b=s;while(n--)*a++=*b++;return d;}
