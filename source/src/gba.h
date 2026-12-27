#pragma once
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed char s8; typedef short s16; typedef int s32;
typedef volatile u16 vu16; typedef volatile u32 vu32;
#define R16(a) (*(vu16*)(0x04000000+(a)))
#define R32(a) (*(vu32*)(0x04000000+(a)))
#define DISPCNT R16(0)
#define PAL_BG ((vu16*)0x05000000)
#define PAL_OBJ ((vu16*)0x05000200)
#define VRAM 0x06000000
#define OBJT(t) (0x06010000+(t)*32)
#define IWRAM_CODE __attribute__((section(".iwram"),long_call,target("arm"),noinline))
#define EWRAM __attribute__((section(".sbss")))
#define dma3(s,d,n,f) do{R32(0xD4)=(u32)(s);R32(0xD8)=(u32)(d);R32(0xDC)=(n)|(f);}while(0)
#define D32 0x84000000u
enum{KA=1,KB=2,KSEL=4,KSTART=8,KR=16,KL=32,KU=64,KD=128,KRS=256,KLS=512};
extern const u8 d_sin[],d_font[],d_fontw[],d_obj[],d_sfx[],d_adt[],d_adn[],d_things[],d_faces[],d_stills[],d_stillpal[]; extern const u8*const d_lv[5],*const d_mus[9];
// object tiles
#define FNT 512
#define SEALT 608
#define CLOCKT 624
#define HANDT 640
#define CURT 656
#define BURST 660
#define VOIDT 676
#define HELDT 740
#define KEYT 804
// level data
typedef struct{ const u8*w[3],*f[3],*c[2]; const u16*fi; const u8*bl,*dark; const u16*pal; int gloss; }Lev; extern Lev L; 
extern u8 cell[256]; extern int lift; // 0 open, 1 wall, 2 lifting door (lift 0..64)
extern int vx,vy,va; // eye: 1/4096 cell, angle 65536
extern u8 still[240*128]; extern u16 zb[240];
void render(u8*pg); IWRAM_CODE void refine(void);
typedef struct{ const u8*tex; s16 tw,th,x,y,w,h; u16 z; u8 fx,amt,shadow; }Spr; // fx 1 flash 2 dissolve 3 ghost
extern Spr sp[16]; extern int nsp; IWRAM_CODE void sprmove(u8*pg,const Spr*s); IWRAM_CODE void compose(u8*pg);
IWRAM_CODE void copy(const void*s,void*d,int bytes);
// audio
typedef struct{const s8*p;int n;}Shot;
typedef struct{ const u8*mus,*musp;int mlen,mpos,pl,pr,il,ir; volatile int mvol,mtar; Shot fx[3]; }Audio;
extern Audio au; extern volatile u32 vbl; extern s16 adt[]; extern u8 adn[];
void music(int track); void sfx(int i);
// system
extern int nobj; extern u32 keys,kpress; extern int page; extern vu32 g_dbg[16];
u32 rnd(void); int isin(int a);
#define icos(a) isin((a)+16384)
void obj(int x,int y,int tile,int shape,int size,int pal,int flip); void objaff(int cx,int cy,int tile,int size,int pal,int ang,int scale);
void htext(int x,int y,const char*s,int pal); int hnum(char*b,int v);
void beginframe(void); void endframe(int minv); void flip(void); void fade(int out); u8*backpage(void); void vsync(void);
extern int both; int text(int x,int y,const char*s,int col); int textn(int x,int y,const char*s,int n,int col); int textw(const char*s); void rect(int x,int y,int w,int h,int c);
int rd8(int a); void wr8(int a,int v);
void game(void);
static inline u32 cyc(void){u32 h=R16(0x10C),l=R16(0x108),h2=R16(0x10C); if(h!=h2){l=R16(0x108);h=h2;} return h<<16|l;}
