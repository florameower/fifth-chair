// The archive, in the console's 32KB of fast RAM: ray-cast walls, textured floors and ceilings, live reflections, billboards, audio.
#include "gba.h"
int cut=128,top; Lev L; u8 cell[256]; int lift,vx,vy,va; EWRAM u8 still[240*128]; u16 zb[240]; Spr sp[16]; int nsp;
#define FOC 143
static u8 tbuf[72] __attribute__((aligned(4))); 
typedef struct{ int t,dv; const u8*tex; u8 hh,m,r3,_; }Col; static Col col[120],dr[120]; static int ddx[120],ddy[120]; static u8 isdoor[120],cov[120],rr3[120];
IWRAM_CODE static u32 udiv(u32 n,u32 d){ u32 q=0,r=0; if(!d)return ~0u; int s=0; while(!(n&0xFF000000)&&s<32){n<<=8;s+=8;} for(int i=32-s;i>0;i--){ r=r<<1|n>>31; n<<=1; q<<=1; if(r>=d){r-=d;q|=1;} } return q; }
static int rd[64]; // row distance, 1/4096 cell
static inline __attribute__((always_inline)) int cast(int dx,int dy,int skip,int*fu,int*face){
  int ax=dx<0?-dx:dx,ay=dy<0?-dy:dy,cx=vx>>12,cy=vy>>12; int px=vx&4095,py=vy&4095; int c=cy<<4|cx; int gx=dx>0?4096-px:px,gy=dy>0?4096-py:py; int sx=gx*ay,sy=gy*ax,ix=ay<<12,iy=ax<<12,stx=dx>0?1:-1,sty=dy>0?16:-16,k; const u8*C=cell;
  for(;;){ if(sx<sy){ c+=stx; k=C[c]; if(k&&!(k==2&&skip)){ int t=udiv((u32)gx<<14,ax); int u=(vy+(t*dy>>14))&4095; if(dx>0)*face=c*4+3; else{*face=c*4+1;u=4095-u;} *fu=u; return k==2?-t:t; } sx+=ix; gx+=4096; }
    else{ c+=sty; k=C[c]; if(k&&!(k==2&&skip)){ int t=udiv((u32)gy<<14,ay); int u=(vx+(t*dx>>14))&4095; if(dy>0){*face=c*4;u=4095-u;} else *face=c*4+2; *fu=u; return k==2?-t:t; } sy+=iy; gy+=4096; } }
}
static inline __attribute__((always_inline)) void setcol(Col*q,int t,int u,int f){
  if(t<300)t=300; int H=udiv(FOC*4096,t),hh=(H+1)>>1,r3=(3*H+1)>>1; q->t=t; q->hh=hh>64?64:hh; q->r3=r3>64?64:r3; q->dv=t*1833>>8; int n=L.fi[f];
  if(t<13500){q->m=0;q->tex=L.w[0]+(n<<12)+((u>>6)<<6);} else if(t<26000){q->m=1;q->tex=L.w[1]+(n<<10)+((u>>7)<<5);} else {q->m=2;q->tex=L.w[2]+(n<<8)+((u>>8)<<4);} }
static inline __attribute__((always_inline)) u8*load(const Col*q){ u32*d=(u32*)(tbuf+4); const u32*s=(const u32*)q->tex; int n=16>>q->m; u8*b=tbuf+4;
  if(n==16)asm volatile("ldmia %0!,{r3-r10}\n stmia %1!,{r3-r10}\n ldmia %0!,{r3-r10}\n stmia %1!,{r3-r10}":"+r"(s),"+r"(d)::"r3","r4","r5","r6","r7","r8","r9","r10","memory"); else for(int i=n;i;i--)*d++=*s++;
  b[-1]=b[0]; b[n*4]=b[n*4-1]; return b; }
IWRAM_CODE static void floors(u8*pg,int fx,int fy,const u8*lo,const s8*hi,const u8*lo3,const s8*hi3){
  int a=120,b=-1,a3=120,b3=-1;
  for(int s=4;s<64;s++){
    if(lo[s]<a)a=lo[s]; if(hi[s]>b)b=hi[s]; if(lo3[s]<a3)a3=lo3[s]; if(hi3[s]>b3)b3=hi3[s]; int n=b-a+1; if(n<=0)continue; if(b==119&&(n&1)){a--;n++;} // columns go in pairs: start one early (a wall covers it) rather than spill onto the next row
    int d=rd[s]; int m=d<9000?0:d<20000?1:2; int st=32768/(2*s+1); int q=d<7000?0x100000:0; int su=-fy*st,sv=fx*st; u32 u=((u32)vx<<16)+d*ddx[a]*4+(s&1?q:-q),v=((u32)vy<<16)+d*ddy[a]*4+(s&2?q:-q); if(a&1)q=-q,u+=2*(s&1?q:-q); int s1=su+(s&1?-2*q:2*q),s2=su-(s&1?-2*q:2*q);
    u16*p=(u16*)(pg+(64+s)*240)+a,*c=(u16*)(pg+(63-s)*240)+a; const u8*F=L.f[m],*C=L.c[m?1:0]; int cnt=(n+1)>>1;
    u32 t,u0=u,v0=v; int k=cnt; int s1b=s1,s2b=s2;
    if(m==0) asm volatile("1: mov %[t],%[v],lsr #22\n add %[t],%[F],%[t],lsl #10\n ldrb %[t],[%[t],%[u],lsr #22]\n add %[u],%[u],%[a]\n add %[v],%[v],%[sv]\n orr %[t],%[t],%[t],lsl #8\n strh %[t],[%[p]],#2\n mov %[t],%[v],lsr #22\n add %[t],%[F],%[t],lsl #10\n ldrb %[t],[%[t],%[u],lsr #22]\n add %[u],%[u],%[b]\n add %[v],%[v],%[sv]\n orr %[t],%[t],%[t],lsl #8\n strh %[t],[%[p]],#2\n subs %[k],%[k],#1\n bne 1b\n":[t]"=&r"(t),[u]"+r"(u),[v]"+r"(v),[p]"+r"(p),[k]"+r"(k):[F]"r"(F),[a]"r"(s1b),[b]"r"(s2b),[sv]"r"(sv):"cc","memory");
    else if(m==1) for(k=cnt*2;k;k--){ int x=F[(v>>23)<<9|u>>23]; *p++=x|x<<8; u+=su;v+=sv; } else for(k=cnt*2;k;k--){ int x=F[(v>>24)<<8|u>>24]; *p++=x|x<<8; u+=su;v+=sv; }
    u=u0;v=v0;k=cnt;
    if(!m) asm volatile("1: mov %[t],%[v],lsr #23\n add %[t],%[F],%[t],lsl #9\n ldrb %[t],[%[t],%[u],lsr #23]\n add %[u],%[u],%[a]\n add %[v],%[v],%[sv]\n orr %[t],%[t],%[t],lsl #8\n strh %[t],[%[p]],#2\n mov %[t],%[v],lsr #23\n add %[t],%[F],%[t],lsl #9\n ldrb %[t],[%[t],%[u],lsr #23]\n add %[u],%[u],%[b]\n add %[v],%[v],%[sv]\n orr %[t],%[t],%[t],lsl #8\n strh %[t],[%[p]],#2\n subs %[k],%[k],#1\n bne 1b\n":[t]"=&r"(t),[u]"+r"(u),[v]"+r"(v),[p]"+r"(c),[k]"+r"(k):[F]"r"(C),[a]"r"(s1b),[b]"r"(s2b),[sv]"r"(sv):"cc","memory");
    else for(k=cnt*2;k;k--){ int x=C[(v>>24)<<8|u>>24]; *c++=x|x<<8; u+=su;v+=sv; }
    n=b3-a3+1; if(L.gloss&&n>0){ const u8*B=L.bl+(s<20?0:s<40?45056:90112); u=((u32)vx<<16)+d*ddx[a3]*12; v=((u32)vy<<16)+d*ddy[a3]*12; su*=3;sv*=3; p=(u16*)(pg+(64+s)*240)+a3; C=L.c[1]; if(d*3<11000)C=0; if(!C)C=L.c[1]; for(const u8*q=rr3+a3;n;n--){ if(*q++<=s){ int x=C[(v>>24)<<8|u>>24]; x=B[(*p&255)<<8|x]; *p=x|x<<8; } p++; u+=su;v+=sv; } }
  }
}
IWRAM_CODE static void walls(u8*pg){
  for(int c=0;c<120;c++){ Col*q=col+c; u32 t; int cover=0; const u8*b;
    if(isdoor[c]){ Col*d=dr+c; b=load(d); int m=d->m,hh=d->hh,dv=d->dv>>m; int v=(32<<16>>m)-(hh*dv)+(dv>>1)+(lift<<16>>m); int k=(64<<16>>m)-v; k=k<=0?0:(int)udiv(k,dv)+1; if(k>hh*2)k=hh*2; cover=64-hh+k; u16*p=(u16*)(pg+(64-hh)*240)+c; // the lifting door first: whatever it hides is never drawn
      if(k)asm volatile("1: ldrb %[t],[%[b],%[v],asr #16]\n add %[v],%[v],%[dv]\n subs %[n],%[n],#1\n orr %[t],%[t],%[t],lsl #8\n strh %[t],[%[p]],#240\n bne 1b\n":[t]"=&r"(t),[v]"+r"(v),[p]"+r"(p),[n]"+r"(k):[b]"r"(b),[dv]"r"(dv):"cc","memory"); }
    cov[c]=cover;
    b=load(q); int m=q->m,hh=q->hh,dv=q->dv>>m; int v=(32<<16>>m)-(hh*dv)+(dv>>1); int y=64-hh,n=hh; if(cover>y){ int k=(cover-y+1)>>1; if(k>n)k=n; y+=k*2; n-=k; v+=k*2*dv; } u16*p=(u16*)(pg+y*240)+c; int o=m?0:0x5000; if(c&1)o=-o; int d1=dv-2*o,d2=dv+2*o; v+=o;
    if(n>0)asm volatile("1: ldrb %[t],[%[b],%[v],asr #16]\n add %[v],%[v],%[d1]\n orr %[t],%[t],%[t],lsl #8\n strh %[t],[%[p]],#240\n ldrb %[t],[%[b],%[v],asr #16]\n add %[v],%[v],%[d2]\n orr %[t],%[t],%[t],lsl #8\n strh %[t],[%[p]],#240\n subs %[n],%[n],#1\n bne 1b\n":[t]"=&r"(t),[v]"+r"(v),[p]"+r"(p),[n]"+r"(n):[b]"r"(b),[d1]"r"(d1),[d2]"r"(d2):"cc","memory");
    if(L.gloss&&hh<64){ int s=hh,e=q->r3; v=(96<<16>>m)-(hh*dv)-(dv>>1); // mirrored in the floor
      if(cover>64+s){ int k=cover-64-s; s+=k; v-=k*dv; p+=k*120; }
      while(s<e){ int z=s<20?20:s<40?40:64; const u8*B=L.bl+(s<20?0:s<40?45056:90112); if(z>e)z=e; int k=z-s; s=z; u32 w;
        asm volatile("1: ldrb %[t],[%[p]]\n ldrb %[w],[%[b],%[v],asr #16]\n sub %[v],%[v],%[dv]\n orr %[t],%[w],%[t],lsl #8\n ldrb %[t],[%[B],%[t]]\n subs %[k],%[k],#1\n orr %[t],%[t],%[t],lsl #8\n strh %[t],[%[p]],#240\n bne 1b\n":[t]"=&r"(t),[w]"=&r"(w),[v]"+r"(v),[p]"+r"(p),[k]"+r"(k):[b]"r"(b),[dv]"r"(dv),[B]"r"(B):"cc","memory"); } }
  }
}
static u8 lo[65],lo3[65]; static s8 hi[65],hi3[65];
IWRAM_CODE static void rays(int fx,int fy){
  for(int i=0;i<65;i++)lo[i]=lo3[i]=120,hi[i]=hi3[i]=-1;
  for(int c=0;c<120;c++){ int k=(2*c+1-120)*14665>>7; int dx=fx-(fy*k>>14),dy=fy+(fx*k>>14); ddx[c]=dx;ddy[c]=dy; int u,f; int t=cast(dx,dy,0,&u,&f); isdoor[c]=0;
    if(t<0){ isdoor[c]=1; setcol(dr+c,-t,u,f); t=cast(dx,dy,1,&u,&f); }
    setcol(col+c,t,u,f); int h=col[c].hh,r=col[c].r3; if(isdoor[c]){ int H=dr[c].hh,k=((64-lift)*2*H>>6)-H; if(k>h)h=k>H?H:k; if(k>r)r=k; } zb[c*2]=zb[c*2+1]=t>65535?65535:t; if(c<lo[h])lo[h]=c; hi[h]=c; rr3[c]=r; if(c<lo3[r])lo3[r]=c; hi3[r]=c; }
}
void rinit(void){ for(int s=0;s<64;s++)rd[s]=FOC*4096/(2*s+1); }
void render(u8*pg){ int fx=icos(va),fy=isin(va); u32 a=cyc(); rays(fx,fy); u32 b=cyc(); floors(pg,fx,fy,lo,hi,lo3,hi3); u32 c=cyc(); walls(pg); g_dbg[4]=b-a;g_dbg[5]=c-b;g_dbg[6]=cyc()-c; }
// Standing still: every pixel gets its own ray, with ordered-dither filtering between texels. Drawn once into RAM; creatures are laid over it.
static const s8 dx4[16]={-7,1,-5,3, 5,-3,7,-1, -4,4,-6,2, 6,-2,4,0};
IWRAM_CODE void refine(void){
  extern int gfx,gfy; int fx=gfx,fy=gfy;
  for(int c=0;c<240;c++){ int k=(2*c+1-240)*14665>>8; int dx=fx-(fy*k>>14),dy=fy+(fx*k>>14),u,f; int t=cast(dx,dy,1,&u,&f); zb[c]=t>65535?65535:t;
    Col q; int ju=dx4[(c&3)*4]; int m0=t<9000?1:0; static u8 tb2[72]; if(m0){ int w=u-17; if(w<0)w=0; setcol(&q,t,w,f); load(&q); u32*z=(u32*)tb2,*y=(u32*)tbuf; for(int i=0;i<18;i++)z[i]=y[i]; u+=17; if(u>4095)u=4095; } setcol(&q,t,u,f); const u8*b=load(&q),*b2=m0?tb2+4:b; int m=q.m,hh=q.hh,dv=q.dv>>m; int v=(32<<16>>m)-(hh*dv)+(dv>>1); u8*p=still+(64-hh)*240+c; const s8*J=dx4+(c&3)*4;
    for(int y=0;y<hh*2;y++){ int vv=(v+(m0?J[y&3]*3300:0))>>16; *p=((y^c)&1)?b[vv]:b2[vv]; p+=240; v+=dv; }
    int vm=(96<<16>>m)-(hh*dv)-(dv>>1); u8*g=still+(63-hh)*240+c; const u8*C1=L.c[1];
    for(int s=hh;s<64;s++){ int d=rd[s]; int o=d<7000?J[s&3]*0x8000*4:0,o2=d<7000?J[(s+2)&3]*0x8000*4:0; u32 U=((u32)vx<<16)+d*dx*4,V=((u32)vy<<16)+d*dy*4; int x; 
      if(d<11000){ x=L.f[0][((V+o2)>>22)<<10|(U+o)>>22]; *g=L.c[0][((V+o2)>>23)<<9|(U+o)>>23]; } else { x=d<24000?L.f[1][(V>>23)<<9|U>>23]:L.f[2][(V>>24)<<8|U>>24]; *g=C1[(V>>24)<<8|U>>24]; } g-=240;
      if(L.gloss){ int w; if(vm>=0){w=b[vm>>16];vm-=dv;} else { U=((u32)vx<<16)+d*dx*12;V=((u32)vy<<16)+d*dy*12; w=C1[(V>>24)<<8|U>>24]; } int z=s+(J[s&3]>>1); x=L.bl[(z<20?0:z<40?45056:90112)+(x<<8|w)]; }
      *p=x; p+=240; } }
}
int gfx,gfy; 
IWRAM_CODE void copy(const void*s,void*d,int bytes){ int n=bytes>>5; if(n)asm volatile("1: ldmia %0!,{r4-r11}\n stmia %1!,{r4-r11}\n subs %2,%2,#1\n bne 1b\n":"+r"(s),"+r"(d),"+r"(n)::"r4","r5","r6","r7","r8","r9","r10","r11","cc","memory"); const u32*a=s;u32*b=d; for(n=(bytes&31)>>2;n;n--)*b++=*a++; }
IWRAM_CODE void sprmove(u8*pg,const Spr*s){ // while walking: double-wide pixels, clipped by wall depth
  if(s->w<2||s->h<2)return;
  if(s->shadow){ const u8*dk=L.dark; int hy=s->y+s->h-1-s->h/22,r=s->w>>1,ry=s->w/11+1,cx=s->x+r,q=ry*ry; if(r>0)for(int y=hy-ry<0?0:hy-ry;y<=hy+ry&&y<128;y++){ int d=y-hy,e=r-d*d*r/q*3/4,x0=(cx-e)&~1,x1=cx+e; if(x0<0)x0=0; if(x1>240)x1=240; u16*p=(u16*)(pg+y*240+x0); for(int x=x0;x<x1;x+=2,p++)if(zb[x]>=s->z&&(lift>=64||y>=cov[x>>1]||s->z<=dr[x>>1].t))*p=dk[*p&255]*257; } }
  int su=udiv(s->tw<<16,s->w),sv=udiv(s->th<<16,s->h); int x0=s->x&~1,x1=s->x+s->w; if(x0<0)x0=0; if(x1>240)x1=240; while(x0<x1&&zb[x0]<s->z)x0+=2; while(x1>x0&&zb[x1-1]<s->z)x1-=2; if(x1<=x0)return; int y0=s->y<0?0:s->y,y1=s->y+s->h; if(y1>128)y1=128; int u0=(x0-s->x)*su; if(u0<0)u0=0; 
  for(int y=y0;y<y1;y++){ const u8*t=s->tex+((y-s->y)*sv>>16)*s->tw; u16*p=(u16*)(pg+y*240+x0); int u=u0; int n=(x1-x0)>>1;
    if(lift<64)for(int c=x0>>1;n>0;n--,c++){ int q=t[u>>16]; if(q&&(y>=cov[c]||s->z<=dr[c].t))*p=q|q<<8; p++; u+=su*2; } // a lifting door hides whoever stands behind it
    else for(;n>0;n--){ int q=t[u>>16]; if(q)*p=q|q<<8; p++; u+=su*2; } }
}
static u32 line[60];
IWRAM_CODE void compose(u8*pg){
  static int su[16],sv[16]; for(int i=0;i<nsp;i++){ su[i]=udiv(sp[i].tw<<16,sp[i].w?sp[i].w:1); sv[i]=udiv(sp[i].th<<16,sp[i].h?sp[i].h:1); } u8*L8=(u8*)line; const u8*dk=L.dark;
  for(int y=top;y<cut;y++){ copy(still+y*240,line,240);
    for(int i=0;i<nsp;i++){ const Spr*s=sp+i; 
      if(s->shadow){ int hy=s->y+s->h-1-s->h/22,r=s->w>>1,ry=s->w/11+1,d=y-hy; if(d<0)d=-d; if(d<=ry&&r>0){ int cx=s->x+r,e=r-(d*d*r/(ry*ry)>>0)*3/4-((d&1)); for(int x=cx-e;x<cx+e;x++)if(x>=0&&x<240&&zb[x]>=s->z)L8[x]=dk[L8[x]]; } }
      int r=y-s->y; if(r<0||r>=s->h)continue; const u8*t=s->tex+(r*sv[i]>>16)*s->tw; int x=s->x,n=s->w,u=0,U=su[i],z=s->z; if(x<0){u=-x*U;n+=x;x=0;} if(x+n>240)n=240-x; u8*p=L8+x; int fx=s->fx;
      if(!fx&&!z){ for(;n>0;n--){ int q=t[u>>16]; if(q)*p=q; p++; u+=U; } }
      else for(;n>0;n--,p++,u+=U,x++){ int q=t[u>>16]; if(!q||zb[x]<z)continue; if(fx==1)q=241; else if(fx==2){ if((((x*29)^(y*53)^(x*y))&63)<s->amt)continue; } else if(fx==3){ if((x+y)&1)continue; } else if(fx==4)q=dk[q]; *p=q; } }
    copy(line,pg+y*240,240); }
}
// ---- audio: stereo ADPCM music and three effect voices
#define N 304
s8 abuf[2][N*2]; static s16 tl[N],tr[N]; static int mono[N]; s16 adt[89*16]; u8 adn[89*16]; Audio au;
IWRAM_CODE static void addshot(Shot*s,int vol){ const s8*p=s->p; int n=s->n; if(!n)return; int m=n<N?n:N; int*d=mono; for(int i=m;i;i--)*d++ +=*p++*vol; s->p=p; s->n=n-m; }
IWRAM_CODE void mix(void){
  int half=(vbl&1)?0:N; Audio*a=&au; if(a->mvol<a->mtar){a->mvol+=6;if(a->mvol>a->mtar)a->mvol=a->mtar;} else if(a->mvol>a->mtar){a->mvol-=6;if(a->mvol<a->mtar)a->mvol=a->mtar;}
  { u32*z=(u32*)mono; for(int i=0;i<N;i+=4){z[0]=0;z[1]=0;z[2]=0;z[3]=0;z+=4;} }
  const u8*s=a->mus;
  if(s){ s=a->musp; int pl=a->pl,pr=a->pr,il=a->il,ir=a->ir; const s16*T=adt; const u8*X=adn; s16*l=tl,*r=tr;
    for(int i=N;i;i--){ u32 b=*s++; int j=(il<<4)|(b&15),k=(ir<<4)|(b>>4); pl+=T[j]; il=X[j]; pr+=T[k]; ir=X[k]; *l++=pl; *r++=pr; }
    a->musp=s; a->pl=pl;a->pr=pr;a->il=il;a->ir=ir; if(++a->mpos>=a->mlen){a->mpos=0;a->musp=a->mus;a->pl=a->pr=0;a->il=a->ir=30;} }
  addshot(a->fx,110); addshot(a->fx+1,110); addshot(a->fx+2,110); int mv=a->mus?a->mvol:0;
  s8*Lp=abuf[0]+half,*R=abuf[1]+half; const s16*l=tl,*r=tr; const int*m=mono;
  for(int i=N;i;i--){ int q=*m++<<8,x=(*l++*mv+q)>>16,y=(*r++*mv+q)>>16; if((u32)(x+128)>255)x=x<0?-128:127; if((u32)(y+128)>255)y=y<0?-128:127; *Lp++=x; *R++=y; }
}
IWRAM_CODE void vblank_work(void){ vbl++;
  if(!(vbl&1)){ R16(0xC6)=0;R16(0xD2)=0; R32(0xBC)=(u32)abuf[0];R32(0xC0)=0x040000A0; R32(0xC8)=(u32)abuf[1];R32(0xCC)=0x040000A4; R16(0x82)|=0x8800; R32(0xC4)=0xB6400004; R32(0xD0)=0xB6400004; }
  mix(); }
asm(".section .iwram,\"ax\",%progbits\n.arm\n.global isr\n.type isr,%function\nisr:\n mov r0,#0x04000000\n add r0,r0,#0x200\n ldrh r1,[r0,#2]\n strh r1,[r0,#2]\n mov r2,#0x03000000\n add r2,r2,#0x8000\n ldrh r3,[r2,#-8]\n orr r3,r3,r1\n strh r3,[r2,#-8]\n"
 " tst r1,#1\n bxeq lr\n mrs r3,spsr\n stmfd sp!,{r3,lr}\n mov r3,#0x9f\n msr cpsr_c,r3\n stmfd sp!,{r0-r3,r12,lr}\n bl vblank_work\n ldmfd sp!,{r0-r3,r12,lr}\n mov r3,#0x92\n msr cpsr_c,r3\n ldmfd sp!,{r3,lr}\n msr spsr_cxsf,r3\n bx lr\n.text\n");
