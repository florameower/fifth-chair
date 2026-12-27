#include "gba.h"
#include "sfx.h"
#include "mus.h"
#ifndef SEED
#define SEED 777
#endif
volatile u32 vbl; EWRAM u16 oam[512]; int nobj,naff; u32 keys,kpress; int page,both; u32 lastv; EWRAM vu32 g_dbg[16]; void isr(void);
u32 rnd(void){static u32 s=SEED; s=s*1664525u+1013904223u; return s>>8;}
int isin(int a){ const s16*t=(const s16*)d_sin; a&=65535; int i=a>>6,f=a&63; int p=t[i],q=t[(i+1)&1023]; return p+((q-p)*f>>6); }
void vsync(void){ asm volatile("swi 0x05":::"r0","r1","r2","r3"); }
void music(int t){ static int cur=-1; static Audio kept; static int keptid=-1; if(t==cur)return; const u8*was=au.mus; au.mus=0; if(cur>=1&&cur<=5&&was){ kept=au; keptid=cur; } cur=t; if(t<0)return; // a floor's tune waits while you argue, then carries on
  if(t==keptid&&(t>=1&&t<=5)){ au.pl=kept.pl;au.pr=kept.pr;au.il=kept.il;au.ir=kept.ir;au.mpos=kept.mpos;au.musp=kept.musp; au.mvol=0; } else { au.pl=au.pr=0;au.il=au.ir=30;au.mpos=0;au.musp=d_mus[t];au.mvol=au.mtar; } au.mlen=mustab[t]; au.mus=d_mus[t]; }
void sfx(int i){ static int k; k=(k+1)%3; Shot*s=au.fx+k; s->n=0; s->p=(const s8*)d_sfx+sfxtab[i][0]; s->n=sfxtab[i][1]; }
u8*backpage(void){return (u8*)(VRAM+(page?0:0xA000));}
void obj(int x,int y,int t,int sh,int sz,int pal,int fl){ if(nobj>127||x<=-64||x>=240||y<=-64||y>=160)return; u16*o=oam+nobj++*4; o[0]=(y&255)|sh<<14; o[1]=(x&511)|sz<<14|fl<<12; o[2]=t|pal<<12; }
void objaff(int cx,int cy,int t,int sz,int pal,int ang,int sc){ if(nobj>127||naff>31)return; int w=8<<sz,x=cx-w,y=cy-w; if(x<=-w*2||x>=240||y<=-w*2||y>=160)return; // sc: 256 = 1:1
  u16*o=oam+nobj++*4; o[0]=(y&255)|0x300; o[1]=(x&511)|naff<<9|sz<<14; o[2]=t|pal<<12; int k=65536/(sc<8?8:sc); u16*a=oam+naff++*16; int s=isin(ang)*k>>14,c=icos(ang)*k>>14; a[3]=c;a[7]=s;a[11]=-s;a[15]=c; }
void htext(int x,int y,const char*s,int pal){ for(;*s;s++){ if(*s!=' ')obj(x,y,FNT+*s-32,0,0,pal,0); x+=*s=='.'||*s==':'||*s=='\''||*s=='I'?5:7; } }
int hnum(char*b,int v){ int n=0; if(v<0){b[n++]='-';v=-v;} char t[12];int k=0; do{t[k++]='0'+v%10;v/=10;}while(v); while(k)b[n++]=t[--k]; b[n]=0; return n; }
void beginframe(void){ u32 k=~R16(0x130)&0x3ff; kpress=k&~keys; keys=k; nobj=naff=0; }
void flip(void){ page^=1; }
void endframe(int minv){ for(int i=nobj;i<128;i++)oam[i*4]=0x200;
  do vsync(); while(vbl-lastv<(u32)minv); g_dbg[1]+=vbl-lastv; g_dbg[2]++; if(vbl-lastv>(u32)minv)g_dbg[3]++; lastv=vbl; DISPCNT=4|0x40|0x400|0x1000|(page?0x10:0); dma3(oam,0x07000000,256,D32); }
void fade(int out){ for(int i=0;i<=16;i+=2){ vsync(); vsync(); R16(0x50)=0xFF; R16(0x54)=out?i:16-i; } lastv=vbl; }
static u8*cv(int k){return (u8*)(VRAM+((page^k)?0xA000:0));}
static inline void px(u16*r,int x,int c){ u16*p=r+(x>>1); *p=x&1?(*p&0xff)|c<<8:(*p&0xff00)|c; }
int textw(const char*s){int w=0;for(;*s&&*s!='\n';s++)w+=d_fontw[*s-32];return w;}
int textn(int x,int y,const char*s,int n,int col){ const u16*F=(const u16*)d_font; int x0=x; for(;*s&&n;s++,n--){ if(*s=='\n'){x=x0;y+=13;continue;} const u16*g=F+(*s-32)*14; for(int k=0;k<=both;k++){ u8*pg=cv(k); for(int j=0;j<14;j++){ u32 b=g[j]; u16*r=(u16*)(pg+(y+j)*240); for(int i=0;b;i++,b>>=1)if(b&1&&x+i-1<240)px(r,x+i-1,col); } } x+=d_fontw[*s-32]; } return x; }
int text(int x,int y,const char*s,int col){ return textn(x,y,s,9999,col); }
void rect(int x,int y,int w,int h,int c){ for(int k=0;k<=both;k++){ u8*pg=cv(k); for(int j=y;j<y+h;j++){ u16*r=(u16*)(pg+j*240); int i=x,e=x+w; if(i&1&&i<e)px(r,i++,c); for(;i+1<e;i+=2)r[i>>1]=c*257; if(i<e)px(r,i,c); } } }
#define SR ((volatile u8*)0x0E000000)
int rd8(int a){return SR[a];} void wr8(int a,int v){SR[a]=v;}
int main(void){ for(int i=0;i<89*16;i++){adt[i]=((const s16*)d_adt)[i];adn[i]=d_adn[i];} for(int i=0;i<16;i++)g_dbg[i]=0; au.mtar=au.mvol=190;
  R16(0x50)=0xFF; R16(0x54)=16; R16(0x0C)=1; R16(0x20)=0x100;R16(0x22)=0;R16(0x24)=0;R16(0x26)=0x100;R32(0x28)=0;R32(0x2C)=0;
  copy(d_obj,(void*)OBJT(FNT),296*32); 
  { static const u16 p[8][7]={ {0x7FFF,0x0842,0x7FFF,0x1D7F,0x0CD2,0x18DD,0},{0x7FFF,0x0842,0x6BCE,0x4EC6,0x35C2,0,0},{0x7FFF,0x0842,0x4B7F,0x1E3C,0x0970,0,0},{0x7FFF,0x0842,0x4A5F,0x18DA,0x0C6F,0,0},{0x7FFF,0x0842,0x7E9A,0x6D70,0x4488,0,0},{0x3BDF,0x0842,0,0,0,0,0},{0x23EA,0x0842,0,0,0,0,0},{0x2D9F,0x0842,0,0,0,0,0} };
    for(int i=0;i<8;i++)for(int j=0;j<7;j++)PAL_OBJ[i*16+1+j]=p[i][j]; PAL_OBJ[8*16+1]=0x7170; PAL_OBJ[9*16+1]=0x18DD; }
  *(vu32*)0x03007FFC=(u32)isr; R16(0x204)=0x4317; 
  R16(0x84)=0x80; R16(0x82)=0x9A0C; R16(0x80)=0; R16(0x88)=(R16(0x88)&0x3FF)|0x4000; R16(0x04)=8; R16(0x200)=1; R16(0x208)=1; vsync(); R16(0x100)=65536-924; R16(0x102)=0x80;
  R16(0x108)=0;R16(0x10C)=0;R16(0x10A)=0x80;R16(0x10E)=0x84; game(); return 0; }
asm(".section .rodata\n.global savetype\nsavetype: .ascii \"SRAM_V113\\0\\0\\0\"\n.text\n");
