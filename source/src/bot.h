// A tireless tester: plays through the real screens and rules. Enabled only in test builds.
static u32 blog_n; EWRAM u32 blog[64][4]; static int bt_t,bt_s; static u8 bvis[256],bpar[256];
static int bh(void){ int m=999; for(int h=0;h<4;h++){int p=S.hp[h]<=0?0:S.hp[h]*100/mhp(h); if(p<m)m=p;} return m; }
static int besttarget(int h){ if(BOT==2){for(int i=0;i<ne;i++)if(en[i].hp>0)return i;} int b=-1,bs=-1; for(int i=0;i<ne;i++)if(en[i].hp>0){ int s=en[i].vd?300:en[i].ns&&en[i].seal[0]==h?200:0; s+=100-en[i].hp*100/en[i].mhp; if(s>bs)bs=s,b=i; } return b; }
static int low(void){ int b=0,m=999; for(int h=0;h<4;h++)if(S.hp[h]>0){int p=S.hp[h]*100/mhp(h); if(p<m)m=p,b=h;} return b; } static int heldm(void){ for(int h=0;h<4;h++)if(S.hp[h]<=0)return h; return -1; }
static int bsk; 
int bot_pick(int k,int n){ int h=act; 
  if(k==17){ if(BOT==2){for(int q=0;q<4;q++)if(!done[q])return q;} for(int q=0;q<4;q++)if(!done[q]){ for(int i=0;i<ne;i++)if(en[i].hp>0&&!en[i].vd&&en[i].ns&&en[i].seal[0]==q)return q; } for(int q=0;q<4;q++)if(!done[q])return q; return 0; }
  if(k==18){ if(BOT==2)return S.hp[low()]*100/mhp(low())<35&&S.inv[1]?2:0; bsk=-1; int l=S.hp[low()]*100/mhp(low()),d=heldm(),t=besttarget(h),m=S.mp[h]; int big=en[0].id>=10; int charge=0; for(int i=0;i<ne;i++)charge|=en[i].charge&&en[i].hp>0;
    if(h==1){ if(d>=0&&S.lv>=5&&m>=9)bsk=2; else if(S.lv>=8&&m>=12&&l<45)bsk=3; else if(l<45&&m>=4)bsk=0; else if(big&&S.lv>=3&&m>=14&&en[t].seal[0]==1)bsk=1; }
    if(h==0){ if(big&&S.lv>=8&&m>=14&&en[t].ns>=3)bsk=3; else if(m>=5&&!en[t].vd&&en[t].ns&&en[t].seal[0]!=0&&(big||en[t].ns==1))bsk=0; }
    if(h==2){ if(S.lv>=8&&m>=12&&en[t].vd)bsk=3; else if(m>=5&&en[t].vd&&big)bsk=0; }
    if(h==3){ if(charge&&m>=5)bsk=0; else if(S.lv>=8&&m>=12&&big&&en[t].ns>=2)bsk=3; else if(S.lv>=5&&!coffee&&big&&S.mp[1]<9)bsk=2; }
    if(bsk>=0)return 1; if(d>=0&&S.inv[2])return 2; if(l<35&&S.inv[1])return 2; if(big&&S.mp[1]<4&&S.inv[0]&&S.hp[1]>0)return 2; return 0; }
  if(k==12)return besttarget(h); if(k==13)return bsk; if(k==14)return low(); if(k==15)return heldm()<0?0:heldm(); if(k==16)return 1;
  if(k==19)return heldm()>=0&&S.inv[2]?2:S.hp[low()]*100/mhp(low())<35&&S.inv[1]?1:0; if(k==22)return 1; if(k==23)return low(); if(k==24)return heldm();
  if(k==10){ static int st; if(!st){st=1;return 0;} if(S.inv[1]<4&&S.money>=30)return 2; if(S.inv[2]<2&&S.money>=60)return 3; if(S.inv[0]<4&&S.money>=45)return 1; st=0; return 4; }
  return 0; }
u32 botkeys(void){ static u32 last; if((vbl&3)==0)return 0; 
  { static u8 lf=99; if(S.fl!=lf){ lf=S.fl; if(blog_n<60){ u32*q=blog[blog_n++]; q[0]=S.fl|S.lv<<8|bh()<<16; q[1]=vbl; q[2]=S.steps|S.fights<<16; q[3]=S.money|S.inv[0]<<16|S.inv[1]<<20|S.inv[2]<<24; } } }
   
  g_dbg[10]=S.x|S.y<<8|S.fl<<16|S.d<<24; g_dbg[11]=S.steps; g_dbg[12]=S.lv|S.fights<<16;
  // breadth-first search over what can be walked now
  static u8 qn[256]; int h=0,t=0,s=S.y*16+S.x; for(int i=0;i<256;i++)bvis[i]=0; qn[t++]=s; bvis[s]=1; int goal=-1,gp=0,hurt_=bh()<45&&!S.inv[1]||bh()<30; int sw=-1; int want[8],wn=0;
  while(h<t){ int k=qn[h++]; for(int d=0;d<4;d++){ int n=k+DX[d]+DY[d]*16; char c=at(n); int o=BIT(S.open[S.fl],n); if(bvis[n])continue; int p=0;
      if(c=='W')p=hurt_?9:0; else if((c=='C'||c=='n'||c=='k')&&!o)p=5; else if(c>='1'&&c<='4'&&c-'1'==S.clk)p=4; else if(c=='M'&&!o)p=bh()<70?0:3; else if(c=='B'&&!S.boss)p=bh()<80?0:2; else if(c=='E'&&S.boss)p=1; else if(c=='s'&&sw<0){ sw=n; bpar[n]=d; }
      if(p>gp){ gp=p;goal=n;bpar[n]=d; }
      int pass=!cell[n]||c=='D'||c=='h'||(c=='K'&&(S.fl==1?S.clk>=4:S.fl==4?S.guard==7:S.key)); if((c=='C'||c=='B'||c=='M')&&!o)pass=0; if(!pass)continue; bvis[n]=1; bpar[n]=d; qn[t++]=n; } }
  if(goal<0&&bh()<80){ for(int i=0;i<256;i++)if(at(i)=='W'){ for(int d=0;d<4;d++){int k=i-DX[d]-DY[d]*16; if(bvis[k]){goal=i;bpar[i]=d;}} } } if(goal<0)goal=sw; if(goal<0){  return 0; }
  int k=goal,d=bpar[k]; while(k-DX[d]-DY[d]*16!=s){ k-=DX[d]+DY[d]*16; d=bpar[k]; }
  if(at(k)=='u'&&d==0){ if(S.d!=2)return KL; return KD; } if(S.d==d)return KU; return ((d-S.d)&3)==3?KL:KR; }
