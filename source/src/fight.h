// Disputes. Every opponent is a document: break its seals from the lowest one up and it is VOID.
typedef struct{ int id,hp,mhp,ns,cx,base,w,h; u8 seal[4],vd,skip,charge,flash,die,lunge,turn; }En; static En en[3]; static int ne,shake,vst,vsi,bx_,by_,bt; 
static struct{s16 x,y,t,v;u8 p;}pop[6]; static int guardall,cover,lastseal,coffee; static u8 bound[4],grd[4]; static int hurt[4];
static void pops(int x,int y,int v,int p){ static int k; k=(k+1)%6; pop[k].x=x;pop[k].y=y;pop[k].t=26;pop[k].v=v;pop[k].p=p; }
static void reseal(En*e){ e->ns=foe[e->id].seals; int s=rn(4); for(int i=0;i<4;i++)e->seal[i]=foe[e->id].sp==X_SAME?s:rn(4); if(foe[e->id].sp!=X_SAME)for(int i=1;i<e->ns;i++)if(e->seal[i]==e->seal[i-1])e->seal[i]=(e->seal[i]+1+rn(3))&3; }
static int alive(void){int n=0;for(int i=0;i<ne;i++)n+=en[i].hp>0;return n;} static int up(void){int n=0;for(int h=0;h<4;h++)n+=S.hp[h]>0;return n;}
static int tcur=-1;
static void bdraw(void){ nsp=0; int f=vbl/7,sx=shake?((vbl>>1&1)?shake:-shake):0; if(shake)shake--; 
  for(int i=0;i<ne;i++){ En*e=en+i; if(e->hp<=0&&(!e->die||e->die>=64))continue; const Thing*t=&things[foe[e->id].th]; Spr*q=sp+nsp++; int k=256+e->lunge*8,w=e->w*k>>8,h=e->h*k>>8; q->tex=d_things+t->off+(e->vd?0:(f+i*3)%t->n)*t->w*t->h; q->tw=t->w;q->th=t->h;q->w=w;q->h=h;q->x=e->cx-w/2+(e->flash?sx*2:0);q->y=e->base-h+(e->lunge>>1);q->z=0;q->shadow=1;q->fx=0; if(e->flash&2)q->fx=1; if(e->hp<=0){q->fx=2;q->amt=e->die;e->die+=3;q->shadow=0;} if(e->flash)e->flash--; if(e->lunge)e->lunge--; }
  u32 c0=cyc(); compose(backpage()); c0=cyc()-c0; if(c0>g_dbg[15])g_dbg[15]=c0; flip(); 
  for(int k=0;k<6;k++)if(pop[k].t){ char b[8]; int n=hnum(b,pop[k].v); int r=26-pop[k].t; htext(pop[k].x-n*4,pop[k].y-(r<8?r*2:16),b,pop[k].p); pop[k].t--; }
  if(bt){ objaff(bx_,by_,BURST,2,5,bt*2000,(12-bt)*30+100); bt--; }
  if(vst){ int s=vst>22?256+(vst-22)*70:256; objaff(en[vsi].cx,en[vsi].base-en[vsi].h/2,VOIDT,3,8,-2600,s); vst--; }
  for(int i=0;i<ne;i++){ En*e=en+i; if(e->hp<=0)continue; int x=e->cx+e->w/2-9; if(x>222)x=222; for(int j=0;j<e->ns;j++)obj(x+(j?0:(vbl>>4&1)),(cut<109?cut+3:e->base)-17-j*15,SEALT+e->seal[j]*4,0,1,1+e->seal[j],0); if(e->vd&&!(vst&&vsi==i))objaff(e->cx,e->base-e->h/2,VOIDT,3,8,-2600,200); if(e->charge&&(vbl>>3&1))htext(e->cx-3,e->base-e->h-6<top+2?top+2:e->base-e->h-6,"!",7); if(tcur==i)obj(e->cx-e->w/2-12+((vbl>>3)&3),e->base-e->h/2-8,CURT,0,1,5,0); }
  for(int h=0;h<4;h++)if(S.hp[h]>0)obj(h*60+17,144,SEALT+h*4,0,1,1+h,0);
  endframe(2); }
static void wait(int n){ while(n-->0){ bf0(); if(kpress&KA)n-=8; bdraw(); } }
static void strip(const char*s,int c){ if(cut!=109)stale=2; box(109,19); both=1; text(6,112,s,c); both=0; }
static void msg(const char*s){ strip(s,241); wait(24); }
static void msg3(const char*a,const char*b,const char*c){ char t[90]; t[0]=0; cat(t,a);cat(t,b);cat(t,c); msg(t); }
static int grid(int x,int y,int cols,int cw,const char*const*it,int n,int cur,int kind,const char*const*d){ // -1 back, -2/-3 other member; d: what the top bar says of each
#ifdef BOT
  { int r=bot_pick(kind,n); for(int i=0;i<3;i++){bf0();bdraw();} return r; }
#endif
  for(;;){ both=1; for(int i=0;i<n;i++){ int X=x+i%cols*cw,Y=y+i/cols*15; rect(X,Y,cw-2,14,i==cur?243:244); text(X+3,Y,it[i],i==cur?240:241); } both=0; if(d)topbar(d[cur]); int c=cur; while(c==cur){ bf0(); if(kpress&KL)cur=(cur+n-1)%n; if(kpress&KR)cur=(cur+1)%n; if(kpress&KU){ if(cols==5)return -2; cur=(cur+n-cols)%n; } if(kpress&KD){ if(cols==5)return -3; cur=(cur+cols)%n; } if(kpress&KA){topbar(0);sfx(S_OK);return cur;} if(kpress&KB){topbar(0);return -1;} bdraw(); } sfx(S_BLIP); } }
static void foebar(int i){ box(109,19); both=1; int x=text(6,112,foe[en[i].id].n,241)+8; rect(x,115,62,8,240); int w=en[i].hp*60/en[i].mhp; rect(x+1,116,w<1?1:w,6,246); both=0; }
static int target(void){ int i=0; while(en[i].hp<=0)i++; if(alive()==1)return i;
#ifdef BOT
  return bot_pick(12,ne);
#endif
  for(;;){ tcur=i; foebar(i); int c=i; while(c==i){ bf0(); if(kpress&KR){do i=(i+1)%ne;while(en[i].hp<=0);} if(kpress&KL){do i=(i+ne-1)%ne;while(en[i].hp<=0);} if(kpress&KA){tcur=-1;sfx(S_OK);return i;} if(kpress&KB){tcur=-1;return -1;} bdraw(); } sfx(S_BLIP); } }
static void breakseal(int i){ En*e=en+i; if(!e->ns)return; bx_=e->cx+e->w/2-1; if(bx_>230)bx_=230; by_=e->base-9; bt=12; sfx(S_STAMP); for(int j=1;j<e->ns;j++)e->seal[j-1]=e->seal[j]; e->ns--; wait(5); if(!e->ns&&e->hp>0){ e->vd=2; e->charge=0; vsi=i; vst=30; sfx(S_VOID); shake=5; wait(16); } }
static void strike(int h,int i,int s,int mul,int any){ En*e=en+i; if(e->hp<=0)return; int d=atk(h)*mul/100*(90+rn(21))/100,m=!e->vd&&e->ns&&(any||e->seal[0]==s); d-=foe[e->id].def/2; if(e->vd)d=d*2; else if(m)d=d*3/2; else if(e->ns)d=e->id>=10?d*2/5:d/2; if(d<1)d=1; lastseal=s;
  e->hp-=d; e->flash=8; shake=3; pops(e->cx,e->base-e->h/2,d,e->vd?5:m?6:1); sfx(S_HIT); wait(6); if(e->hp<=0){ e->hp=0;e->die=1; sfx(S_PAPER); wait(10); } else if(m)breakseal(i); }
static void hurtm(int h,int d){ if(S.hp[h]<=0)return; if(cover&&S.hp[2]>0&&h!=2)h=2; d-=def(h)*7/10; if(cover&&h==2)d/=2; if(grd[h])d/=2; if(guardall)d/=2; if(d<1)d=1; S.hp[h]-=d; if(S.hp[h]<=0){S.hp[h]=0;} pops(h*60+44,126,d,7); sfx(S_HURT); act=h; hud(); wait(5); act=-1; hud(); }
static int anyone(void){ int h; do h=rn(4); while(S.hp[h]<=0); return h; }
static void foeturn(int i){ En*e=en+i; const Foe*F=&foe[e->id]; if(e->hp<=0||!up())return; if(e->vd==2){ e->vd=1; return; } if(e->vd==1){ e->vd=0; reseal(e); msg3(F->n," is refiled and resealed.",""); } if(e->skip){ e->skip=0; msg3(F->n," is still dated yesterday. It waits.",""); return; }
  e->turn++; int a=F->atk*((e->id<10?102:96)+rn(25)+(S.fl?18:0))/100; int sp=F->sp; 
  if(sp==X_ALLBIG){ if(e->charge){ e->charge=0; msg3(F->n,e->id==14?" reads all of your names!":e->id==13?" cuts to commercial!":" swings all the way back!",""); e->lunge=14; shake=6; for(int h=0;h<4;h++)hurtm(h,a*5/4); return; } if(e->turn%3==2){ e->charge=1; msg3(F->n,e->id==14?" wets a finger and finds its place.":e->id==13?" counts down from three.":" draws back. Void it, or brace."," "); return; } if(e->id==14&&e->hp*2<e->mhp&&rn(3)==0){ sp=X_BIND; } }
  int r=rn(100); 
  if(sp==X_INK&&r<45){ int h=anyone(); e->lunge=10; msg3(F->n," drinks ink from ",hname[h]); S.mp[h]-=5; if(S.mp[h]<0)S.mp[h]=0; hurtm(h,a*3/4); return; }
  if(sp==X_BIND&&r<35){ int h=anyone(); e->lunge=10; msg3(F->n," ties up ",hname[h]); bound[h]=1; hurtm(h,a*3/4); return; }
  if(sp==X_ALL&&r<45){ e->lunge=12; msg3(F->n," addresses the whole room.",""); for(int h=0;h<4;h++)hurtm(h,a*13/20); return; }
  if(sp==X_RESEAL&&r<45){ for(int j=0;j<ne;j++)if(en[j].hp>0&&!en[j].vd&&en[j].ns<4){ for(int q=en[j].ns;q>0;q--)en[j].seal[q]=en[j].seal[q-1]; en[j].seal[0]=3; en[j].ns++; sfx(S_STAMP); msg3(F->n," adds a seal to ",foe[en[j].id].n); return; } }
  e->lunge=10; if(sp==X_TWICE&&r<50){ msg3(F->n," serves two at once.",""); hurtm(anyone(),a*3/4); if(up())hurtm(anyone(),a*3/4); return; }
  { int h=anyone(); static const char*const v[3]={" files against "," objects to "," leans on "}; msg3(F->n,v[rn(3)],hname[h]); hurtm(h,a); } }
static int skill(int h){ const char*n[4],*d[4]; char lab[4][28]; int k=0; while(k<4&&skl[h][k].lv<=S.lv){ lab[k][0]=0; cat(lab[k],skl[h][k].n); cat(lab[k]," "); if(skl[h][k].cost)catn(lab[k],skl[h][k].cost); n[k]=lab[k]; d[k]=skl[h][k].d; k++; } box(94,34); int i=grid(3,96,2,118,n,k,0,13,d); if(i<0)return 0; const Skill*s=&skl[h][i]; if(S.mp[h]<s->cost||(h==3&&i==2&&coffee)){ sfx(S_NO); msg(S.mp[h]<s->cost?"Not enough ink.":"The pot is empty."); return 0; }
  strip(s->d,247); int t=0; if(s->tgt==0){ t=target(); if(t<0)return 0; } if(s->tgt==1){ t=member(h==1?(i==2?15:14):16); if(t<0)return 0; if(i==0&&h==1&&S.hp[t]<=0||h==1&&i==2&&S.hp[t]>0){sfx(S_NO);return 0;} }
  S.mp[h]-=s->cost; hud(); strip(s->n,243); En*e=en+t;
  switch(h*4+i){ case 0:strike(h,t,0,120,1);break; case 1:e->skip=1;e->charge=0;sfx(S_TICK);strike(h,t,0,60,0);break; case 2:for(int j=0;j<ne;j++)strike(h,j,0,100,0);break; case 3:strike(h,t,0,130,1);while(e->ns&&e->hp>0)breakseal(t);break;
    case 4:heal(t,26+S.lv*5);sfx(S_HEAL);pops(t*60+44,126,26+S.lv*5,6);hud();wait(10);break; case 5:strike(h,t,1,190,0);break; case 6:S.hp[t]=mhp(t)*2/5;sfx(S_HEAL);hud();wait(10);break; case 7:for(int j=0;j<4;j++)heal(j,22+S.lv*4);sfx(S_HEAL);hud();wait(10);break;
    case 8:strike(h,t,2,85,0);strike(h,t,2,85,0);break; case 9:cover=1;sfx(S_LOCK);msg("Kane steps in front.");break; case 10:for(int j=0;j<ne;j++)strike(h,j,2,100,0);break; case 11:strike(h,t,2,300,0);break;
    case 12:guardall=1;sfx(S_DOOR);msg("The grille comes down.");break; case 13:{int l=lastseal<0?3:lastseal;strike(h,t,3,90,0);strike(h,t,l,90,0);}break; case 14:coffee=1;S.mp[t]+=14;if(S.mp[t]>mmp(t))S.mp[t]=mmp(t);sfx(S_HEAL);hud();wait(10);break; case 15:strike(h,t,3,110,1);for(int j=0;j<2&&e->ns&&e->hp>0;j++)breakseal(t);break; }
  return 1; }
static int need(int l){ return 14*l*l+12*l; }
static int fight(int a,int b,int c){ // 1 won, 2 left, 0 held
  int id[3]={a,b-1,c-1}; ne=1+(b>0)+(c>0); int boss=a>=10; S.fights++; hkey[0]=hkey[1]=hkey[2]=hkey[3]=0; sfx(S_ENC); for(int i=0;i<=16;i++){ vsync(); R16(0x50)=0xBF; R16(0x54)=i; } R16(0x54)=16; settle(); 
  for(int y=0;y<128;y++)for(int x=0;x<240;x++){ int k=y*240+x; if(y<14&&((x+y)&1))still[k]=L.dark[still[k]]; } for(int x=0;x<240;x++)zb[x]=65535;
  for(int i=0;i<ne;i++){ En*e=en+i; e->id=id[i]; const Foe*F=&foe[id[i]]; const Thing*t=&things[F->th]; e->hp=e->mhp=a>=10?F->hp:F->hp*5/4; e->vd=e->skip=e->charge=e->flash=e->die=e->lunge=e->turn=0; int s=a>=15?112:ne==3?78:boss?100:100; e->w=t->w*s/100;e->h=t->h*s/100; e->base=106; e->cx=ne==1?120:ne==2?68+i*104:42+i*78; reseal(e); }
  if(ne==3){ en[1].base=100; } music(boss?7:6); act=-1; coffee=0; lastseal=-1; for(int h=0;h<4;h++){done[h]=bound[h]=grd[h]=0;} for(int k=0;k<6;k++)pop[k].t=0; vst=bt=0; tcur=-1; hud(); { char t[60]; t[0]=0; cat(t,foe[a].n); if(ne>1)cat(t,ne==2?" and one other":" and company"); cat(t,boss?".":" would like a word."); strip(t,241); } inb=1; bf0(); bdraw(); bf0(); bdraw(); for(int j=16;j>=0;j-=2){ R16(0x54)=j; bf0(); bdraw(); } wait(16);
  if(S.fights==1){ static const char*const tip[4]={"They carry seals. Break the LOWEST one first.","Each of you breaks the kind on your card.","None left? VOID. Stunned, and hit double.","Up and down pick who acts, in any order."}; for(int i=0;i<4;i++){ strip(tip[i],247); 
#ifdef BOT
    wait(4);
#else
    do{ bf0(); obj(228,112,CURT,0,1,5,0); bdraw(); }while(!(kpress&KA)); sfx(S_BLIP);
#endif
  } }
  int res=-1; while(res<0){ guardall=cover=0; for(int h=0;h<4;h++){ grd[h]=0; done[h]=S.hp[h]<=0; if(bound[h]&&S.hp[h]>0){ bound[h]=0; done[h]=1; hud(); msg3(hname[h]," is still tied up in it.",""); } } 
    int h=0,cmd[4]={0,0,0,0}; for(;;){ int left=0; for(int q=0;q<4;q++){ if(S.hp[q]<=0)done[q]=1; left+=!done[q]; } if(!left||!alive()||res>=0)break; 
#ifdef BOT
      h=bot_pick(17,4);
#endif
      while(done[h])h=(h+1)&3; act=h; hud(); static const char*const it[5]={"Strike","Skill","Item","Guard","Leave"}; if(cut!=109)stale=2; box(109,19); obj(0,0,0,0,0,0,0); int q=grid(3,111,5,47,it,5,cmd[h],18,0); if(q==-2){do h=(h+3)&3;while(done[h]);sfx(S_BLIP);continue;} if(q==-3||q==-1){do h=(h+1)&3;while(done[h]);sfx(S_BLIP);continue;} cmd[h]=q; int ok=0;
      if(q==0){ int t=target(); if(t>=0){ strip(hname[h],243); strike(h,t,h,100,0); ok=1; } } else if(q==1)ok=skill(h);
      else if(q==2){ char n[3][24]; const char*l[3]; for(int k=0;k<3;k++){itemlabel(n[k],k);l[k]=n[k];} box(94,34); int k=grid(3,96,2,118,l,3,0,19,idesc); if(k>=0){ strip(idesc[k],247); int m=member(22+k); if(m>=0){ ok=useitem(k,m); if(!ok)sfx(S_NO); hud(); if(ok)wait(10); } } }
      else if(q==3){ grd[h]=1; ok=1; sfx(S_LOCK); } else { if(boss){ sfx(S_NO); msg("There is no form for that."); } else { ok=1; if(rn(100)<65){ sfx(S_PAPER); msg("You leave, politely, and quickly."); res=2; } else { msg("It has your name now. No leaving."); for(int z=0;z<4;z++)done[z]=1; } } }
      if(ok)done[h]=1; act=-1; if(cut!=109){stale=2;} }
    if(res>=0)break; if(!alive()){ res=1; break; } act=-1; hud(); for(int i=0;i<ne;i++){ foeturn(i); if(!up()){res=0;break;} } }
  for(int h=0;h<4;h++)done[h]=0; 
  if(res==1){ int x=0; for(int i=0;i<ne;i++)x+=foe[en[i].id].xp; S.xp+=x; int f=8+x*6/10,p=f*85/100; S.money+=p; if(S.money>9990)S.money=9990; char t[90]; t[0]=0; cat(t,"Resolved. Fee $");catn(t,f);cat(t,": $");catn(t,p);cat(t," to you, $");catn(t,f-p);cat(t," to them."); sfx(S_CHIME); hud(); strip(t,241); wait(40); if(!boss&&rn(100)<22){ int k=rn(2); if(S.inv[k]<9){S.inv[k]++; msg3("Left on the floor: ",iname[k],".");} }
    while(S.lv<12&&S.xp>=need(S.lv)){ int o[4]; for(int q=0;q<4;q++)o[q]=mhp(q); S.xp-=need(S.lv); S.lv++; for(int q=0;q<4;q++){ if(S.hp[q]>0)S.hp[q]+=mhp(q)-o[q]; S.mp[q]+=4; if(S.mp[q]>mmp(q))S.mp[q]=mmp(q); } sfx(S_LEVEL); hud(); t[0]=0; cat(t,"Promoted. You are all grade ");catn(t,S.lv);cat(t,"."); strip(t,247); wait(40); for(int q=0;q<4;q++)for(int k=0;k<4;k++)if(skl[q][k].lv==S.lv&&S.lv>1){ sfx(S_CHIME); msg3(hname[q]," learns ",skl[q][k].n); wait(12); } } }
  if(res==0){ sfx(S_VOID); strip("Everyone is HELD.",246); wait(50); }
  hud(); fade(1); inb=0; cut=128; stale=2; for(int h=0;h<4;h++)if(res==1&&S.hp[h]<=0)S.hp[h]=1; R16(0x54)=0; return res; }
