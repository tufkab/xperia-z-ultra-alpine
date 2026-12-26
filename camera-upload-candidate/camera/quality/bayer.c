// SPDX-License-Identifier: GPL-2.0-only
// RAW10 BGGR. Reconstruct RGB at the centre of each 2x2 cell before scaling.
typedef unsigned char u8;
typedef unsigned int u32;
static inline int clip(int a,int b,int x){return x<a?a:x>b?b:x;}
static inline int raw(const u8 *a,int x) {
 const u8 *g=a+(x>>2)*5;
 return (g[x&3]<<2) | ((g[4]>>((x&3)*2))&3);
}
static inline int aligned(const u8 *a,const u8 *b,int x,int z) {
 return (9*raw(a,x)+3*raw(a,z)+3*raw(b,x)+raw(b,z)+8)>>4;
}
// Histogram of raw green and robust neutral candidates, ignoring very dark
// or clipped cells. Stats are consumed only inside the local viewer.
void meter(const u8 *src,int w,int h,int pitch,u32 *v) {
 for(int i=0;i<272;i++)v[i]=0;
 for(int y=8;y<h-8;y+=14) {
  const u8 *a=src+y*pitch,*b=a+pitch;
  for(int x=8;x<w-8;x+=14){
   int B=raw(a,x)-64,R=raw(b,x+1)-64,G=((raw(a,x+1)+raw(b,x)+1)>>1)-64;
   int weight=(x>w/4 && x<3*w/4 && y>h/4 && y<3*h/4)?3:1;
   v[clip(0,255,(G+64)>>2)]+=weight;
   v[256]+=weight;
   if(R>=938||G>=938||B>=938)v[257]+=weight;
   if(G<36||G>895||R<16||B<16||R>900||B>900)continue;
   if(10*G<8*R||10*G>32*R||10*G<7*B||10*G>32*B)continue;
   v[258]+=R;v[259]+=G;v[260]+=B;v[261]++;
  }
 }
}
void render(const u8 *src,u8 *dst,const u8 *lut,int w,int h,int pitch,int rot,int zoom,int detail,u8 *tmp) {
 int W=w>>1,H=h>>1;
 int ww=zoom?W>>1:W,hh=zoom?H>>1:H;
 int left=zoom?(W-ww)/2:0, top=zoom?(H-hh)/2:0;
 for(int j=0;j<hh;j++) {
  int y=2*(j+top);
  const u8 *a=src+y*pitch,*b=a+pitch,*prev=y?b-2*pitch:b,*next=y<h-2?a+2*pitch:a;
  u8 *q=tmp+j*ww*3;
  for(int i=0;i<ww;i++) {
   int x=2*(i+left),xm=x?x-1:x+1,xp=x<w-2?x+2:x;
   int R=aligned(b,prev,x+1,xm), B=aligned(a,next,x,xp);
   int G=(aligned(a,next,x+1,xm)+aligned(b,prev,x,xp)+1)>>1;
   q[0]=lut[R];q[1]=lut[1024+G];q[2]=lut[2048+B];q+=3;
  }
 }
 for(int j=0;j<hh;j++) {
  int k=j*ww,step=1;
  if(rot==1){k=hh-1-j;step=hh;}
  else if(rot==2){k=(hh-1-j)*ww+ww-1;step=-1;}
  else if(rot==3){k=(ww-1)*hh+j;step=-hh;}
  const u8 *q=tmp+j*ww*3;
  for(int i=0;i<ww;i++,k+=step,q+=3) {
   int r=q[0],g=q[1],b=q[2],l=(r+2*g+b)>>2,sharp=0;
   if(i && j && i<ww-1 && j<hh-1) {
    const u8 *up=q-3*ww,*dn=q+3*ww;
    int delta=g*4-(q[-2]+q[4]+up[1]+dn[1]);
    sharp=clip(-14,14,delta*detail>>5);
    if(delta>-9 && delta<9)sharp=0;
    int dr=(q[-3]+q[3]+up[0]+dn[0])-(q[-2]+q[4]+up[1]+dn[1])-4*(r-g);
    int db=(q[-1]+q[5]+up[2]+dn[2])-(q[-2]+q[4]+up[1]+dn[1])-4*(b-g);
    r+=clip(-12,12,dr>>3);
    b+=clip(-12,12,db>>3);
   }
   dst[3*k]=clip(0,255,r+((r-l)*3>>4)+sharp);
   dst[3*k+1]=clip(0,255,g+((g-l)*3>>4)+sharp);
   dst[3*k+2]=clip(0,255,b+((b-l)*3>>4)+sharp);
  }
 }
}
