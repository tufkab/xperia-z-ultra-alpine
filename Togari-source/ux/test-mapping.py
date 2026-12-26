"""Host test of the exact display mapping and accelerometer decisions."""
from pathlib import Path as P
import subprocess
s=P('ux/lcd.c').read_text()
def section(a,b):return s[s.index(a):s.index(b,s.index(a))]
src='''#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <assert.h>
#include <unistd.h>
#include <fcntl.h>
enum{PW=1080,PH=1920}; int W,H,angle,accel[3]={0,1,2};
static int vector[3];
int sample(int i, int*v){*v=vector[i];return 0;}
struct {int minimum,maximum;}ax={0,PW-1},ay={0,PH-1};
struct {int line_length;}f={1088*4};
uint32_t fb[1088*PH],rect[PW*PH],alpha=0;
#define check(x,msg) assert(x)
#define rx(a,b)
#define open(...) (-1)
'''+section('static void draw(','static void server')+section('static int orientation(','static int rotate')+section('static int clamp(','static int mx')+'''
int main(void){
 int samples[][3]={{460,20,-210},{-17,444,-267},{-440,20,-50},{30,-498,-40}};
 for(int d=0;d<4;d++){
   angle=(d+1)%4;
   for(int i=0;i<3;i++)vector[i]=samples[d][i];
   assert(orientation()==d);
   angle=d;W=d&1?PH:PW;H=d&1?PW:PH;
   vector[2]=-519;vector[0]=-16;vector[1]=7;
   assert(orientation()==d);
   for(int i=0;i<PW*PH;i++)rect[i]=i+1;
   draw(0,0,W,H);
   for(int px=0;px<PW;px++)for(int py=0;py<PH;py++){
'''+section('    int a=clamp','    last_input=time')+'''
    assert(x>=0&&x<W&&y>=0&&y<H);
    assert(fb[py*1088+px]==1+x+y*W);
   }
   printf("angle %d: %dx%d sensor, flat hold and all pixels OK\\n",d,W,H);
 }
}'''
P('ux/test-mapping.c').write_text(src)
subprocess.run(['cc','-O2','ux/test-mapping.c','-o','ux/test-mapping'],check=True)
subprocess.run(['ux/test-mapping'],check=True)
