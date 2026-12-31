#include "gba.h"
#include "sfx.h"
#include "maps.h"
#include "lvoff.h"
#include "tables.h"
extern int gfx,gfy; extern int cut,top;
typedef struct{ u32 magic; char who[10]; u8 fl,x,y,d; u16 money; u8 inv[3]; u8 lv; u16 xp; s16 hp[4],mp[4]; u8 tool[4],coat[4]; u8 open[5][32],seen[5][32]; u8 key,air,clk,meter,boss,guard,snd,won; u32 steps,fights; }Save;
Save S; static int ox,oy; int bots;
#define BIT(a,i) ((a)[(i)>>3]>>((i)&7)&1)
#define SET(a,i) ((a)[(i)>>3]|=1<<((i)&7))
static const s8 DX[4]={1,0,-1,0},DY[4]={0,1,0,-1};
static int mhp(int h){return hb[h][0]+hb[h][1]*(S.lv-1)+S.coat[h]*10;} static int mmp(int h){return hb[h][4]+hb[h][5]*(S.lv-1);} static int atk(int h){return hb[h][2]+(S.lv-1)*7/4+S.tool[h]*5;} static int def(int h){return hb[h][3]+(S.lv-1)*3/4+S.coat[h]*4;}
static int rn(int n){return rnd()%n;}
static void cat(char*d,const char*s){ while(*d)d++; while(*s)*d++=*s++; *d=0; } static void catn(char*d,int n){ char b[12]; hnum(b,n); cat(d,b); }
static int save(void){ S.magic=0x46434852; const u8*p=(u8*)&S; int c=0x3A; for(u32 i=0;i<sizeof S;i++){wr8(16+i,p[i]);c=(c*31+p[i])&0xffff;} wr8(8,c);wr8(9,c>>8); wr8(0,'5'); return 1; }
static int load(void){ u8*p=(u8*)&S; int c=0x3A; if(rd8(0)!='5')return 0; for(u32 i=0;i<sizeof S;i++){p[i]=rd8(16+i);c=(c*31+p[i])&0xffff;} return rd8(8)==(c&255)&&rd8(9)==c>>8&&S.magic==0x46434852; }
#ifdef BOT
int bot_pick(int kind,int n); u32 botkeys(void); static int bui; 
#define POLL() do{ if(bui) {kpress=(vbl&2)?KA:0; keys=kpress;} else {keys=kpress=0;} }while(0)
#else
#define POLL()
#endif
static void bf0(void){ beginframe(); POLL(); }
// ---------------------------------------------------------------- the floor
static char at(int i){ return maps[S.fl][i]; }
static void cells(void){ for(int k=0;k<256;k++){ char c=at(k); int w=0,o=BIT(S.open[S.fl],k); switch(c){case'#':case'W':case'E':case'1':case'2':case'3':case'4':case's':w=1;break;case'D':case'K':case'h':w=!o;break;case'G':w=S.air;break;case'g':w=!S.air;break;} cell[k]=w; } }
static void loadlv(int i){ const u8*b=d_lv[i]; const u32*o=lvoff[i]; L.w[0]=b+o[0];L.w[1]=b+o[1];L.w[2]=b+o[2];L.f[0]=b+o[3];L.f[1]=b+o[4];L.f[2]=b+o[5];L.c[0]=b+o[6];L.c[1]=b+o[7];L.fi=(const u16*)(b+o[8]);L.bl=b+o[9];L.dark=b+o[10];L.pal=(const u16*)(b+o[11]); L.gloss=i!=1; cells(); }
static void pal(void){ for(int k=0;k<256;k++)PAL_BG[k]=L.pal[k]; }
static void eye(int x,int y,int a){ va=a; vx=x-(icos(a)*1434>>14); vy=y-(isin(a)*1434>>14); }
static int anim_; // something on screen moves by itself
static void add(int wx,int wy,int th,int scale,int fr){ // billboard at a map position, 1/4096 cell; scale 256 = one cell tall
  int f=icos(va),g=isin(va),rx=wx-vx,ry=wy-vy; int z=(rx*(f>>2)+ry*(g>>2))>>12; if(z<900||nsp>14)return; int s=(ry*(f>>2)-rx*(g>>2))>>12; const Thing*t=&things[th]; int h=143*16*scale/z,w=h*t->w/t->h; int x=120+143*s/z-w/2,b=64+143*2048/z; if(x>=240||x+w<=0)return;
  int i=nsp++; while(i>0&&sp[i-1].z<z){sp[i]=sp[i-1];i--;} Spr*q=sp+i; q->tex=d_things+t->off+(t->n>1?fr%t->n:0)*t->w*t->h; q->tw=t->w;q->th=t->h;q->x=x;q->w=w;q->h=h;q->y=b-h+(h>>5);q->z=z;q->fx=0;q->shadow=1; if(t->n>1)anim_=1; }
static void objs(void){ nsp=0; anim_=0; int fr=vbl/7; for(int k=0;k<256;k++){ char c=at(k); if(c<'B'||c=='D'||c=='E'||BIT(S.open[S.fl],k))continue; int x=(k&15)*4096+2048,y=(k>>4)*4096+2048; 
  if(c=='C')add(x,y,T_BOX,140,0); else if(c=='n')add(x,y,T_NOTE,110,0); else if(c=='k')add(x,y,T_KEY,130,fr); else if(c=='M')add(x,y,T_CHAIR,205,fr); else if(c=='B'&&!S.boss){ if(S.fl==4){ if((k&15)==8)continue; x+=2048; } add(x,y,T_REDTAPE+S.fl,235,fr); } } }
static void face1(int h,int x,int y,int dim){ const u8*f=d_faces+h*784; for(int k=0;k<=both;k++){ u16*p=(u16*)(VRAM+((page^k)?0xA000:0)+y*240+x); for(int j=0;j<28;j++){ for(int i=0;i<14;i++){ int a=f[j*28+i*2],b=f[j*28+i*2+1]; if(dim)a=L.dark[a],b=L.dark[b]; p[i]=a|b<<8; } p+=120; } } }
static int act=-1; static u8 done[4];
static void bar(int x,int y,int w,int h,int v,int m,int c){ int n=m?v*w/m:0; if(v>0&&n<1)n=1; rect(x,y,n,h,c); rect(x+n,y,w-n,h,240); }
static u32 hkey[4]; 
static void hudone(int h){ int on=act==h,dim=S.hp[h]<=0||done[h]; u32 key=1|on<<1|dim<<2|(S.hp[h]&1023)<<3|(S.mp[h]&255)<<13|(mhp(h)&1023)<<21; if(key==hkey[h])return; int first=!hkey[h]; u32 dif=hkey[h]^key; hkey[h]=key; int x=h*60,o=both; both=1; int fr=on?243:252,bg=on?245:244; 
  if(first||dif&2){ rect(x,128,60,1,fr);rect(x,159,60,1,fr);rect(x,129,1,30,fr);rect(x+59,129,1,30,fr); rect(x+1,129,1,30,bg);rect(x+30,129,29,30,bg);rect(x+2,129,28,1,bg);rect(x+2,158,28,1,bg); } else rect(x+30,129,29,14,bg);
  if(first||dif&4)face1(h,x+2,130,dim); char b[12]; if(S.hp[h]>0){hnum(b,S.hp[h]); text(x+32,128,b,S.hp[h]*4<mhp(h)?251:241);} else text(x+31,128,"HELD",246); 
  bar(x+32,144,25,5,S.hp[h],mhp(h),S.hp[h]*4<mhp(h)?246:249); bar(x+32,152,25,4,S.mp[h],mmp(h),250); both=o; }
static void hud(void){ for(int h=0;h<4;h++)hudone(h); }
static void overlay(void){ // clock and compass
  if(cut<30||top)return;
  int cx=219,cy=18; objaff(cx,cy,HANDT,2>>0,1,(S.meter*65536)/48,256); obj(cx-16,cy-16,CLOCKT,0,2,1,0); static const char*const n[4]={"E","S","W","N"}; htext(cx-3,36,n[S.d],1); if(S.key)obj(6,6,KEYT,0,1,5,0); if(S.fl==3)htext(6,24,S.air?"ON AIR":"OFF AIR",S.air?7:6); }
static void moving(int a){ eye(ox,oy,a); u32 c0=cyc(); render(backpage()); objs(); for(int i=0;i<nsp;i++)sprmove(backpage(),sp+i); c0=cyc()-c0; if(c0>g_dbg[7])g_dbg[7]=c0; g_dbg[8]++; if(c0>540000)g_dbg[0]++; overlay(); flip(); endframe(2); }
static int stale; 
static u32 pic; static u32 here(void){ return (u32)ox<<16|(u32)(oy&0xFFFC)|(u32)S.d; } // which spot the finished picture shows
static void settle(void){ eye(ox,oy,S.d<<14); gfx=icos(va); gfy=isin(va); refine(); stale=2; pic=here(); }
static int inb; static void bdraw(void);
static void idle(void){ // standing still: the view is a finished picture; only creatures are redrawn
  if(inb){bdraw();return;}
  if(pic!=here())settle(); // never show a picture of somewhere else
  objs(); if(anim_||stale){ compose(backpage()); flip(); if(stale)stale--; overlay(); endframe(2); } else { overlay(); endframe(1); } }
// ---------------------------------------------------------------- words
static char buf[640];
static void wrap(const char*s,int w){ char*o=buf; const char*p=s; int x=0; while(*p){ const char*q=p; int n=0; while(*q&&*q!=' '){n+=d_fontw[*q-32];q++;} if(x&&x+n>w){ if(o>buf&&o[-1]==' ')o--; *o++='\n'; x=0; } while(p<q)*o++=*p++; x+=n; if(*p==' '){*o++=' ';p++;x+=d_fontw[0];} } *o=0; }
static void box(int y,int h){ int o=both; both=1; rect(0,y,240,1,243); rect(0,y+1,240,1,240); rect(0,y+2,240,h-3,244); rect(0,y+h-1,240,1,240); both=o; cut=y; }
#define TOPH 19
static void topbar(const char*s){ // what the cursor rests on, described along the top edge; 0 puts the picture back
  if(!s){ if(top){top=0;stale=2;} return; } int o=both; both=1; rect(0,0,240,TOPH-2,244); rect(0,TOPH-2,240,1,240); rect(0,TOPH-1,240,1,243); text(6,2,s,241); both=o; top=TOPH; }
static void portrait(int h){ const Thing*t=&things[T_SANTOS+h]; int o=both; for(int k=0;k<2;k++){ const u8*s=d_things+t->off+56*4; u16*p=(u16*)(VRAM+((page^k)?0xA000:0)+80*240+2); for(int j=0;j<48;j++){ for(int i=0;i<28;i++){ int a=s[i*2],b=s[i*2+1]; p[i]=(a?a:245)|(b?b:245)<<8; } s+=56;p+=120; } } both=o; }
static void say1(const char*s){
  char w=s[0]; int h=w>='0'&&w<='3'?w-'0':-1; int x=8; wrap(s+2,h>=0?172:222); if(h>=0)x=62; const char*p=buf; 
  do{ box(78,50); if(h>=0){portrait(h);} int y=h>=0||w=='P'?93:82; both=1; if(h>=0)text(x,79,hname[h],243); if(w=='P')text(x,79,"Pell, at the window",247); int lines=h>=0||w=='P'?2:3; 
    for(int l=0;l<lines&&*p;l++){ const char*e=p; while(*e&&*e!='\n')e++; int n=e-p,cx=x,k=0; int fast=0; while(k<n){ bf0(); if(kpress&(KA|KB))fast=1; int m=fast?99:2; if(m>n-k)m=n-k; both=1; cx=textn(cx,y+l*15,p+k,m,241); k+=m; both=0; if(!fast&&!(k%6))sfx(S_TICK); idle(); } p=*e?e+1:e; }
#ifdef BOT
    bui=1;
#endif
    int t=0; do{ bf0(); if((t++>>4)&1)obj(226,112,CURT,0,1,5,0); idle(); }while(!(kpress&(KA|KB)));
#ifdef BOT
    bui=0;
#endif
    sfx(S_BLIP); }while(*p);
  both=0; }
static void endsay(void){ cut=128; stale=2; }
static void say(const char*s){ say1(s); endsay(); }
static void sayn(const char*const*s,int n){ for(int i=0;i<n&&s[i];i++)say1(s[i]); endsay(); }
// a list to choose from; returns index or -1. d: what the top bar says of each line (0 for nothing); whoever calls clears the bar
static int pick(int x,int y,int w,const char*const*it,int n,int cur,int kind,const char*const*d){
#ifdef BOT
  { int r=bot_pick(kind,n); for(int i=0;i<4;i++){bf0();idle();} return r; }
#endif
  int o=both; both=1; if(cur>=n)cur=0; 
  for(;;){ for(int i=0;i<n;i++){ rect(x,y+i*14,w,14,i==cur?243:244); text(x+4,y+i*14,it[i],i==cur?240:241); } int c0=cur; both=0; if(d)topbar(d[cur]);
    while(cur==c0){ bf0(); if(kpress&KU)cur=(cur+n-1)%n; if(kpress&KD)cur=(cur+1)%n; if(kpress&KA){sfx(S_OK);both=o;endframe(1);return cur;} if(kpress&KB){both=o;endframe(1);return -1;} idle(); if(n==1)break; } both=1; if(cur!=c0)sfx(S_BLIP); } }
static int member(int kind){ // choose a member on the strip
  int h=0;
#ifdef BOT
  return bot_pick(kind,4);
#endif
  for(;;){ act=h; hud(); int c=h; while(c==h){ bf0(); if(kpress&KL)h=(h+3)&3; if(kpress&KR)h=(h+1)&3; if(kpress&KA){act=-1;hud();sfx(S_OK);return h;} if(kpress&KB){act=-1;hud();return -1;} idle(); } sfx(S_BLIP); } }
// ---------------------------------------------------------------- items
static void heal(int h,int n){ if(S.hp[h]<=0)return; S.hp[h]+=n; if(S.hp[h]>mhp(h))S.hp[h]=mhp(h); }
static int useitem(int i,int h){ if(!S.inv[i])return 0; if(i==0){ if(S.mp[h]>=mmp(h)||S.hp[h]<=0)return 0; S.mp[h]+=20; if(S.mp[h]>mmp(h))S.mp[h]=mmp(h); } if(i==1){ if(S.hp[h]<=0||S.hp[h]>=mhp(h))return 0; heal(h,60); } if(i==2){ if(S.hp[h]>0)return 0; S.hp[h]=mhp(h)/2; } S.inv[i]--; sfx(S_HEAL); return 1; }
static void rest(void){ for(int h=0;h<4;h++){S.hp[h]=mhp(h);S.mp[h]=mmp(h);} }
static void itemlabel(char*b,int i){ b[0]=0; cat(b,iname[i]); cat(b,"  x"); catn(b,S.inv[i]); }
static void shade(void){ // dim the finished picture behind a panel
  for(int y=0;y<128;y++){ u8*p=still+y*240; for(int x=0;x<240;x++)p[x]=L.dark[256+p[x]]; } }
static void drawmap(int x0,int y0){ int o=both; both=1; rect(x0-3,y0-3,118,118,243); rect(x0-2,y0-2,116,116,240); for(int k=0;k<256;k++){ int x=x0+(k&15)*7,y=y0+(k>>4)*7; if(!BIT(S.seen[S.fl],k))continue; char c=at(k); int op=BIT(S.open[S.fl],k),col=254; if(c=='#'||(c=='h'&&!op))col=248-4; else if(c=='D'||c=='h')col=op?242:253; else if(c=='K')col=op?242:246; else if(c=='W')col=243; else if(c=='E')col=248; else if(c=='C')col=op?254:251; else if(c=='G'||c=='g')col=cell[k]?246:242; else if(c=='s')col=251; else if(c>='1'&&c<='4')col=250; else if(c=='B'||c=='M')col=op||(c=='B'&&S.boss)?254:247; rect(x,y,col==244?7:6,col==244?7:6,col); }
  int x=x0+S.x*7,y=y0+S.y*7; rect(x+1,y+1,4,4,246); rect(x+2+DX[S.d]*2,y+2+DY[S.d]*2,2,2,240); both=o; }
static void stats(int h){ char b[80]; int o=both; both=1; rect(126,4,112,122,243); rect(127,5,110,120,244); text(132,6,hname[h],243); text(132,19,hrole[h],242); b[0]=0;cat(b,"Grade ");catn(b,S.lv);text(132,34,b,241); b[0]=0;cat(b,"Standing ");catn(b,S.hp[h]>0?S.hp[h]:0);cat(b,"/");catn(b,mhp(h));text(132,47,b,241); b[0]=0;cat(b,"Ink ");catn(b,S.mp[h]);cat(b,"/");catn(b,mmp(h));text(132,60,b,241); b[0]=0;cat(b,"Strike ");catn(b,atk(h));cat(b,"  Guard ");catn(b,def(h));text(132,73,b,241); text(132,90,tool[h][S.tool[h]],255); text(132,103,coat[h][S.coat[h]],255); both=o; }
static int skillheal(void){ // retrieve and friends, outside a fight
  static const char*const n[3]={"Retrieve","Refile","Reprint"}; static const u8 id[3]={0,2,3}; box(82,46); int k=0; while(k<3&&skl[1][id[k]].lv<=S.lv)k++; const char*d[3]; for(int j=0;j<3;j++)d[j]=skl[1][id[j]].d; int i=pick(4,84,100,n,k,0,20,d); if(i<0)return 0; const Skill*s=&skl[1][id[i]]; if(S.hp[1]<=0||S.mp[1]<s->cost){sfx(S_NO);return 0;} int h=i==2?0:member(21); if(h<0)return 0; if(i==0){ if(S.hp[h]<=0||S.hp[h]>=mhp(h)){sfx(S_NO);return 0;} heal(h,26+S.lv*5); } else if(i==1){ if(S.hp[h]>0){sfx(S_NO);return 0;} S.hp[h]=mhp(h)*2/5; } else for(int q=0;q<4;q++)heal(q,22+S.lv*4); S.mp[1]-=s->cost; sfx(S_HEAL); return 1; }
static void menu(void){ sfx(S_PAPER); int cur=0; 
  for(;;){ top=0; settle(); shade(); static const char*const it[5]={"Use an item","Welleson's files","The party","",
"Close"}; const char*l[5]; for(int i=0;i<5;i++)l[i]=it[i]; l[3]=S.snd?"Music: off":"Music: on"; cut=128; idle();bf0();idle();bf0(); cut=0; drawmap(6,8); both=1; char b[40]; text(128,4,fname[S.fl],243); b[0]=0; cat(b,"$");catn(b,S.money);cat(b,"   Grade ");catn(b,S.lv); text(128,20,b,241); rect(126,36,110,72,243); int i=pick(127,37,108,l,5,cur,-1,0); if(i<0||i==4)break; cur=i;
    if(i==0){ char n[3][24]; const char*q[3]; for(int k=0;k<3;k++){itemlabel(n[k],k);q[k]=n[k];} rect(127,79,108,28,244); int k=pick(127,37,108,q,3,0,-1,idesc); if(k>=0){ int h=member(-1); if(h>=0){ if(!useitem(k,h))sfx(S_NO); hud(); } } }
    else if(i==1){ skillheal(); hud(); } else if(i==2){ int h=0,p=-1; for(;;){ bf0(); if(kpress&(KR|KA))h=(h+1)&3,sfx(S_BLIP); if(kpress&KL)h=(h+3)&3,sfx(S_BLIP); if(kpress&KB)break; if(h!=p)stats(p=h); obj(214,8,SEALT+h*4,0,1,1+h,0); endframe(1); } }
    else { S.snd^=1; au.mtar=S.snd?0:190; } }
  both=0; cut=128; settle(); }
static void seen(void){ for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int x=S.x+i,y=S.y+j; if(x>=0&&y>=0&&x<16&&y<16)SET(S.seen[S.fl],y*16+x);} int x=S.x,y=S.y; for(int n=0;n<6;n++){ x+=DX[S.d];y+=DY[S.d]; if(x<0||y<0||x>15||y>15)break; int k=y*16+x; SET(S.seen[S.fl],k); if(cell[k])break; int sx=DY[S.d]?1:16; SET(S.seen[S.fl],k-sx); SET(S.seen[S.fl],k+sx); } }
static void lift_(int k){ sfx(S_DOOR); cell[k]=2; for(lift=2;lift<=64;lift+=4){ bf0(); moving(S.d<<14); } cell[k]=0; lift=64; }
#include "fight.h"
// ---------------------------------------------------------------- walking about
static void openbox(int k){ int n=0; for(int i=0;i<k;i++)if(at(i)=='C')n++; int b=boxes[S.fl][n],t=b>>4,v=b&15; char s[120]; s[0]=0; SET(S.open[S.fl],k); sfx(S_PAPER); 
  if(t<=B_REI){ S.inv[t]+=v; cat(s,"-:In the box: ");cat(s,iname[t]); if(v>1){cat(s," x");catn(s,v);} cat(s,"."); } else if(t==B_CASH){ S.money+=v*10; cat(s,"-:In the box: petty cash, $");catn(s,v*10);cat(s,". Nobody signs for it."); }
  else if(t==B_TOOL){ S.tool[v]++; cat(s,"-:In the box: ");cat(s,tool[v][S.tool[v]]);cat(s,". ");cat(s,hname[v]);cat(s," strikes harder."); } else { S.coat[v]++; S.hp[v]+=10; cat(s,"-:In the box: ");cat(s,coat[v][S.coat[v]]);cat(s,". ");cat(s,hname[v]);cat(s," stands firmer."); } stale=2; settle(); hud(); sfx(S_CHIME); say(s); }
static void startfloor(int f){ S.fl=f; for(int k=0;k<256;k++)if(at(k)=='S'){S.x=k&15;S.y=k>>4;} for(int d=3;d>=0;d--){ int k=(S.y+DY[d])*16+S.x+DX[d]; char c=at(k); if(c!='#'&&c!='W')S.d=d; } S.key=0;S.clk=0;S.air=1;S.boss=0;S.guard=0;S.meter=0; }
static void place(void){ ox=S.x*4096+2048; oy=S.y*4096+2048; }
static void enterfloor(int card){ loadlv(S.fl); place(); music(S.fl+1); if(card){ static char b[40]; static const char*const no[5]={"First, the bottom","Second","Third","Fourth","Last, the top"}; both=1; rect(0,0,240,160,240); pal(); text(120-textw(no[S.fl])/2,58,no[S.fl],242); text(120-textw(fname[S.fl])/2,74,fname[S.fl],243); both=0; fade(0); for(int i=0;i<100;i++){ bf0(); if(kpress&KA)break; endframe(1);} fade(1); }
  pal(); both=1; rect(0,128,240,32,240); both=0; act=-1; for(int i=0;i<4;i++)done[i]=hkey[i]=0; hud(); cut=128; seen(); settle(); bf0(); idle(); bf0(); idle(); fade(0); }
static void window(void){ static u8 talk; sfx(S_KNOCK); { say(pell[S.fl][talk&1]); talk++; } int c=0; 
  for(;;){ char h[40]; h[0]=0; cat(h,"$");catn(h,S.money); box(56,72); both=1; text(150,60,h,243); text(150,76,"Records window",242); both=0; static const char*const it[5]={"Rest and sign (save)","Coffee   $20","Sandwich   $30","Reinstatement   $60","Leave"}; const char*const d[5]={0,idesc[0],idesc[1],idesc[2],0}; int i=pick(2,58,140,it,5,c,10,d); if(i<0||i==4)break; c=i; if(i==0){ rest(); hud(); sfx(S_STAMP); save(); say1("P:Rested, signed, dated. If you come back HELD, it'll be to here."); } else if(S.money>=icost[i-1]&&S.inv[i-1]<9){ S.money-=icost[i-1]; S.inv[i-1]++; sfx(S_CHIME); } else sfx(S_NO); }
  topbar(0); endsay(); settle(); }
static void held(void){ g_dbg[14]++; fade(1); rest(); for(int h=0;h<4;h++)S.hp[h]=mhp(h)*2/3; S.money-=S.money*15/100; u8 b=S.boss,a=S.air,k=S.key,c=S.clk,g=S.guard; startfloor(S.fl); S.boss=b;S.air=a;S.key=k;S.clk=c;S.guard=g; enterfloor(0); say("P:You were HELD. Nobody's hurt. Nobody is ever hurt, there's a form about it. I've released you. The handling fee is fifteen percent."); }
static int fightboss(int id){ int r=fight(id,0,0); if(r==0){held();return 0;} loadlv(S.fl); pal(); music(S.fl+1); settle(); hud(); return 1; }
static void ending(void); 
static void bump(int nx,int ny){ int k=ny*16+nx; char c=at(k);
  if(c=='D'||c=='h'){ if(c=='h')say("-:A seam in the wall, and a brass handle at hip height. It is a door with better manners."); SET(S.open[S.fl],k); lift_(k); settle(); return; }
  if(c=='K'){ int ok=S.fl==1?S.clk>=4:S.fl==4?S.guard==7:S.key; if(ok){ sfx(S_LOCK); SET(S.open[S.fl],k); lift_(k); settle(); } else { sfx(S_LOCK); say(S.fl==1?"-:No keyhole. Four small brass clock hands are set into the door, all pointing nowhere.":S.fl==4?"-:Three locks. Each one is shaped like the back of a chair.":"-:Locked. The keyhole has been signed for."); } return; }
  if(c=='W'){ window(); return; }
  if(c=='E'){ if(S.boss){ sfx(S_CHIME); say("-:The lift gate folds back. The only button says UP."); fade(1); startfloor(S.fl+1); enterfloor(1); sayn(arrive[S.fl],4); save(); } else say("-:The lift. Its gate is wound shut from the other side by whatever runs this floor."); return; }
  if(c=='s'){ sfx(S_LOCK); S.air^=1; cells(); settle(); say(S.air?"-:The lamp comes on. ON AIR. Somewhere, gates change their minds.":"-:The lamp goes out. OFF AIR. Somewhere, gates change their minds."); return; }
  if(c>='1'&&c<='4'){ if(S.clk>=4){ say("-:It ticks, a little smugly."); return; } sfx(S_TICK); if(c-'1'==S.clk){ S.clk++; sfx(S_CHIME); say(S.clk==4?"-:9:02. All four begin to tick together. Something heavy unlocks.":"-:The hands jump, and it begins to tick."); } else { S.clk=0; sfx(S_NO); say("-:It strikes once and stops. So do the others."); } return; }
  sfx(S_BUMP); }
static int touch(int nx,int ny){ // things that stand in a cell; 1 = blocked
  int k=ny*16+nx; char c=at(k); if(BIT(S.open[S.fl],k))return 0;
  if(c=='C'){ openbox(k); return 1; }
  if(c=='B'&&!S.boss){ sayn(bpre[S.fl],2); if(fightboss(10+S.fl)){ S.boss=1; for(int i=0;i<256;i++)if(at(i)=='B')SET(S.open[S.fl],i); settle(); sayn(bpost[S.fl],2); if(S.fl==4)ending(); } return 1; }
  if(c=='M'){ int g=nx==3?0:nx==12?1:2; say(gpre[g]); if(fightboss(15+g)){ SET(S.open[S.fl],k); S.guard|=1<<g; settle(); sfx(S_LOCK); say("-:The chair sits down. One of the three locks, far off, lets go."); } return 1; }
  return 0; }
static void explore(void){ u32 pend=0;
  for(;;){ bf0();
#ifdef BOT
    keys=kpress=botkeys();
#endif
    u32 k=kpress|pend; pend=0; if(k&KSTART||k&KSEL){ menu(); continue; } int td=S.d,m=-1; if(k&KL)td=S.d-1; else if(k&KR)td=S.d+1; else if(keys&KU)m=S.d; else if(keys&KD)m=S.d+2; else if(keys&KLS)m=S.d+3; else if(keys&KRS)m=S.d+1;
    if(td!=S.d){ sfx(S_TURN); int a=S.d<<14; for(int i=1;i<=7;i++){ static const u16 e[8]={0,18,54,102,154,202,238,256}; moving(a+(td-S.d)*(e[i]<<6)); bf0(); pend|=kpress&(KL|KR|KU); } S.d=td&3; seen(); if(!(pend&(KL|KR))&&!(keys&KU))settle(); else if(keys&KL)pend|=0; continue; }
    if(m>=0||k&KA){ int f=m<0; if(f)m=S.d; m&=3; int nx=S.x+DX[m],ny=S.y+DY[m],i=ny*16+nx; if(cell[i]){ if(m==S.d&&(f||kpress&KU)){ settle(); bump(nx,ny); } else if(kpress&~KA)sfx(S_BUMP); idle(); continue; } if(f&&at(i)!='C'&&at(i)!='B'&&at(i)!='M'){ idle(); continue; }
      { char c=at(i); int o=BIT(S.open[S.fl],i); if(!o&&(c=='C'||c=='B'||c=='M')){ if(m!=S.d||!(kpress&(KU|KA))){ settle(); idle(); continue; } settle(); touch(nx,ny); if(S.won)return; continue; } }
      int gx=nx*4096+2048,gy=ny*4096+2048,x0=ox,y0=oy; sfx(S.steps&1?S_STEP:S_STEP2); for(int j=1;j<=7;j++){ ox=x0+(gx-x0)*j/7;oy=y0+(gy-y0)*j/7; moving(S.d<<14); bf0(); pend|=kpress&(KL|KR|KA); } S.x=nx;S.y=ny;S.steps++; place(); seen(); char c=at(i);
      if(c=='u'&&S.d==0&&m==0){ sfx(S_WARP); for(int j=0;j<8;j++){vsync();R16(0x50)=0xBF;R16(0x54)=j*2;} S.x=8;place();settle();stale=2;idle();for(int j=7;j>=0;j--){vsync();vsync();R16(0x54)=j*2;} R16(0x50)=0xFF; static u8 t; if(t++<2)say("3:We just walked down this hall. We're at the start of it."); pend=0; continue; }
      if(!BIT(S.open[S.fl],i)){ if(c=='n'){ SET(S.open[S.fl],i); settle(); sfx(S_PAPER); say(notes[S.fl]); pend=0; } if(c=='k'){ SET(S.open[S.fl],i); S.key=1; settle(); sfx(S_CHIME); say("-:A brass key, tagged and signed for. By you, apparently, next Tuesday."); pend=0; } }
      S.meter+=2+rn(3); if(S.meter>=40&&S.meter<44)sfx(S_TICK); if(S.meter>=48){ S.meter=0; settle(); const u8*e=enc[S.fl][rn(S.lv<2?2:5)]; int a[3]={0,0,0},n=0; for(int j=0;j<3;j++)if(e[j])a[n++]=e[j]; int r=fight(a[0]-1,a[1],a[2]); if(r==0)held(); else { loadlv(S.fl); pal(); music(S.fl+1); settle(); hud(); } pend=0; continue; }
      if(!(keys&(KU|KD|KLS|KRS))&&!(pend))settle(); continue; }
    idle(); } }
// ---------------------------------------------------------------- stills
static void picture(int i){ copy(d_stills+i*38400,(void*)VRAM,38400); copy(d_stills+i*38400,(void*)(VRAM+0xA000),38400); const u16*p=(const u16*)d_stillpal+i*256; for(int k=0;k<256;k++)PAL_BG[k]=p[k]; }
static void caption(const char*const*s,int n){ for(int i=0;i<n;i++){ const char*q=s[i]; char w=q[0]; wrap(q+2,224); const char*p=buf; do{ both=1; rect(0,112,240,48,240); rect(0,112,240,1,243); int y=115; if(w>='0'&&w<='3'){ text(8,113,hname[w-'0'],243); y=128; } if(w=='P'){text(8,113,"Pell",247);y=128;} for(int l=0;l<(y>120?2:3)&&*p;l++){ const char*e=p; while(*e&&*e!='\n')e++; int k=0,m=e-p,x=8; while(k<m){ bf0(); int c=(keys&(KA|KB))?6:1; if(c>m-k)c=m-k; both=1; x=textn(x,y+l*14,p+k,c,241); k+=c; endframe(1); } p=*e?e+1:e; }
#ifdef BOT
    bui=1;
#endif
    int t=0; do{ bf0(); if((t++>>4)&1)obj(226,142,CURT,0,1,5,0); endframe(1); }while(!(kpress&(KA|KB|KSTART)));
#ifdef BOT
    bui=0;
#endif
    sfx(S_BLIP); if(kpress&KSTART)return; }while(*p); } both=0; }
static void clearobj(void){ bf0(); endframe(1); }
static void nameentry(void){ static const char*const rows[4]={"ABCDEFGHI","JKLMNOPQR","STUVWXYZ-","'. <"}; int x=0,y=0,n=0; char*w=S.who; for(int i=0;i<10;i++)w[i]=0; both=1; rect(0,0,240,160,244); rect(8,8,224,1,243); rect(8,150,224,1,243); text(20,16,"This file was requested by:",241); text(20,134,"A writes, B erases, START signs.",242); 
  for(int dirty=1;;){ bf0();
#ifdef BOT
    { const char*q="TESTER"; while(*q)w[n++]=*q++; break; }
#endif
    if(kpress&KL)x=(x+8)%9,dirty=1; if(kpress&KR)x=(x+1)%9,dirty=1; if(kpress&KU)y=(y+3)&3,dirty=1; if(kpress&KD)y=(y+1)&3,dirty=1; if(kpress&KB&&n)w[--n]=0,dirty=1; if(kpress&KSTART)break; if(y==3&&x>3)x=kpress&KL?3:0; if(kpress&KA){ char c=rows[y][x]; if(c=='<'){if(n)w[--n]=0;} else if(n<9)w[n++]=c; dirty=1; sfx(S_STAMP); }
    if(dirty){ dirty=0; both=1; rect(20,32,200,20,255); text(26,35,w,240); for(int j=0;j<4;j++)for(int i=0;rows[j][i];i++){ int q=i==x&&j==y; rect(24+i*21,60+j*18,18,16,q?243:245); char b[2]={rows[j][i],0}; if(b[0]==' ')text(26+i*21,60+j*18,"sp",q?240:241); else text(29+i*21,61+j*18,b,q?240:241); } } endframe(1); }
  if(!n){ const char*q="THE READER"; for(int i=0;i<9;i++)w[i]=q[i]; w[9]=0; const char*z="READER"; for(int i=0;i<10;i++)w[i]=i<6?z[i]:0; } both=0; }
static void newgame(void){ u32 sn=S.snd; for(u32 i=0;i<sizeof S;i++)((u8*)&S)[i]=0; S.snd=sn&1; S.lv=1; S.money=40; S.inv[0]=1;S.inv[1]=2; rest(); fade(1); loadlv(0); pal(); clearobj(); fade(0); nameentry(); fade(1); clearobj(); picture(1); fade(0); caption(intro,7); fade(1); 
#ifdef FLOOR
  for(int f=0;f<FLOOR;f++)for(int i=0;i<9;i++){ int t=boxes[f][i]>>4,v=boxes[f][i]&15; if(!boxes[f][i])continue; if(t<3)S.inv[t]+=v; else if(t==B_TOOL)S.tool[v]++; else if(t==B_COAT)S.coat[v]++; } S.lv=GRADE; S.money=700; rest(); startfloor(FLOOR); enterfloor(1); return;
#endif
  startfloor(0); enterfloor(1); sayn(arrive[0],4); say("-:Walk with the pad. L and R step sideways. A opens and speaks. START is the map."); }
static void title(void){ music(0); L.dark=d_lv[0]+lvoff[0][10]; int sv=load(); if(!sv)for(u32 i=0;i<sizeof S;i++)((u8*)&S)[i]=0; au.mtar=S.snd?0:190; picture(0); clearobj(); fade(0); int c=sv?0:1,t=0,c0=-1; static const char*const m[2]={"Continue the file","Open a new file"};
  for(;;){ bf0();
#ifdef BOT
    c=1; kpress=t>30?KA:0;
#endif
    if(kpress&(KU|KD|KL|KR)&&sv){c^=1;sfx(S_BLIP);} if(kpress&(KA|KSTART)){sfx(S_STAMP);break;} rnd(); if(c!=c0){ c0=c; both=1; copy(d_stills+143*240,(void*)(VRAM+143*240),17*240); copy(d_stills+143*240,(void*)(VRAM+0xA000+143*240),17*240); text(120-textw(m[c])/2,144,m[c],241); both=0; } if(sv){obj(28,143,CURT,0,1,1,1);obj(196,143,CURT,0,1,1,0);} t++; endframe(1); }
  if(c==1)newgame(); else { fade(1); enterfloor(0); } }
static void ending(void){ static char s[160]; fade(1); clearobj(); music(8); picture(3); both=1; rect(84,62,76,18,255); rect(84,62,76,1,253); rect(84,79,76,1,253); text(122-textw(S.who)/2,64,S.who,240); rect(84,62,76,18,255); both=0; fade(0);
  static const char*const a[]={"-:Sixteen chairs at the table. One more a little way back from it, with a coat on it, the collar turned in.","0:That's the extra. The fifth chair.","2:Fifth? There are seventeen.","0:Four of us came up. The manifest for freight car 2 says five."};
  caption(a,4); sfx(S_PAPER); both=1; text(122-textw(S.who)/2,64,S.who,240); both=0; s[0]=0; cat(s,"-:There is a name tape in the collar. Welleson turns it round to the light. It says ");cat(s,S.who);cat(s,"."); static const char*const b[]={"3:That's who asked for the file.","1:That's who has been reading it.","-:Four people look up. Not at the ceiling. A bit nearer than that. At you."}; const char*q[1]={s}; caption(q,1); caption(b,3);
  static const char*const it[2]={"Sit down","Leave it empty"}; both=1; rect(0,112,240,48,240); rect(0,112,240,1,243); text(8,115,"The chair is yours. It always was.",241); both=0; int c=0; 
#ifdef BOT
  c=BOT_END;
#else
  for(int d=1;;){ bf0(); if(kpress&(KU|KD|KL|KR)){c^=1;d=1;sfx(S_BLIP);} if(d){ d=0; both=1; for(int i=0;i<2;i++){ rect(8+i*112,134,108,16,i==c?243:244); text(14+i*112,135,it[i],i==c?240:241); } both=0; } if(kpress&KA)break; endframe(1); }
#endif
  sfx(S_STAMP); static const char*const sit[]={"-:You sit. The chair is exactly your size, which is the most frightening thing in the building.","0:Seventeen, then. The minutes were right. They were only early.","2:So what's the sixth line? \"Answer in\" what?","-:You find a pen in the coat. The nib is still wet, and violet. You finish the line yourself: ANSWER IN INK."};
  static const char*const lea[]={"-:You turn the collar the right way out, and hang the coat where its owner can find it.","3:In thirty years I never saw anyone just not sit.","1:The Ledger's lost a line. Sixteen. It adds up.","-:On the wall, the torn edge of the creed has grown a last word, in your handwriting: ANSWER IN PERSON."}; caption(c?lea:sit,4);
  fade(1); clearobj(); picture(2); fade(0); static const char*const e[]={"-:Morning. Freight car 2 is still not on the schedule. It leaves on time.","2:Four in, five out. Somebody should correct the manifest.","0:Leave it. Somebody will read it one day.","P:The window's closed! Office is nice. Come back whenever."}; caption(e,4);
  both=1; rect(0,112,240,48,240); rect(0,112,240,1,243); text(8,115,"THE FIFTH CHAIR",243); s[0]=0; cat(s,"Read from the stamp up by ");cat(s,S.who); text(8,128,s,241); s[0]=0; catn(s,S.steps);cat(s," steps, ");catn(s,S.fights);cat(s," disputes, grade ");catn(s,S.lv);cat(s,". Nobody died."); text(8,142,s,242); both=0; S.won=1; g_dbg[9]=0x600D;
  for(int t=0;;t++){ bf0(); endframe(1); if(t>120&&kpress&(KA|KSTART))break; } fade(1); clearobj(); }
void rinit(void); void game(void){ rinit(); lift=64; for(;;){ S.won=0; title(); explore(); } }
#ifdef BOT
#include "bot.h"
#endif
