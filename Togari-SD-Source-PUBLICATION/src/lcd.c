/* Local-only Xvnc client for the C6806 display and MAX1187X. */
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/mman.h>
#include <sys/ioctl.h>
#include <sys/types.h>
#include <linux/fb.h>
#include <linux/input.h>
#include <sys/time.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <fcntl.h>
#include <poll.h>
#include <unistd.h>
#include <errno.h>
#include <stdlib.h>
#include <signal.h>
#include <time.h>

enum { W=1280,H=800, PW=1080,PH=1920 };
/* The phone is sideways. Xfce uses the same 1280x800 geometry as the Mac viewer.
   Center a 1728x1080 desktop between two 96 px margins along the long axis. */
enum { OFFSET=96, WIDTH=1728 };
static int lcd,ts,s,bl;
static int red=0,green=8,blue=16;
static uint32_t *fb,alpha,rect[W*H];
static struct fb_fix_screeninfo f;
static struct fb_var_screeninfo v;
static struct input_absinfo ax,ay;
static int updates,packets;
static time_t last_input;
static int dim;
static void die(const char *msg){perror(msg);exit(1);}
static void check(int yes,const char *msg){if(!yes){fprintf(stderr,"Failed %s\n",msg);exit(1);}}
static int be16(const uint8_t*p){return (p[0]<<8)|p[1];}
static uint32_t be32(const uint8_t*p){return ((uint32_t)be16(p)<<16)|be16(p+2);}
static void set16(uint8_t*p,unsigned n){p[0]=n>>8;p[1]=n;}
static void io(void*mem,size_t n,int tx){
 uint8_t *p=mem;
 while(n){ssize_t got=tx?write(s,p,n):read(s,p,n);
  if(got<0&&errno==EINTR)continue;
  if(got<=0)die(tx?"local X write":"local X read");
  p+=got;n-=got;
 }
}
static void rx(void*p,size_t n){io(p,n,0);}
static void tx(void*p,size_t n){io(p,n,1);}
static void skip(unsigned count){
 uint8_t trash[1024];check(count<=1024*1024,"message size");
 while(count){unsigned n=count>sizeof(trash)?sizeof(trash):count;rx(trash,n);count-=n;}
}
static void request(int inc){
 uint8_t p[10]={3,inc};set16(p+6,W);set16(p+8,H);tx(p,sizeof(p));
}
static void rfb_init(const char *path){
 s=socket(AF_UNIX,SOCK_STREAM,0);
 if(s<0)die("Unix socket");
 struct sockaddr_un addr={.sun_family=AF_UNIX};
 check(strlen(path)<sizeof(addr.sun_path),"socket path");strcpy(addr.sun_path,path);
 if(connect(s,(struct sockaddr*)&addr,sizeof(addr))<0)die("local Xvnc");
 uint8_t a[256];
 rx(a,12);check(!memcmp(a,"RFB 003.008\n",12),"RFB version");tx(a,12);
 rx(a,1);int n=a[0];check(n>0,"Xvnc readiness");rx(a,n);
 check(memchr(a,1,n)!=NULL,"local transport");a[0]=1;tx(a,1);
 rx(a,4);check(!be32(a),"Xvnc status");a[0]=1;tx(a,1);
 rx(a,24);printf("Xfce %dx%d\n",be16(a),be16(a+2));
 check(be16(a)==W&&be16(a+2)==H,"desktop size");skip(be32(a+20));
 uint8_t pix[20]={0,0,0,0,32,24,0,1,0,255,0,255,0,255,red,green,blue,0,0,0};
 tx(pix,sizeof(pix));
 uint8_t raw[8]={2,0,0,1,0,0,0,0};tx(raw,sizeof(raw));request(0);
}
static void brightness(int level){
 if(bl<0)return;
 char b[16];int len=snprintf(b,sizeof(b),"%d\n",level);
 lseek(bl,0,SEEK_SET);if(write(bl,b,len)<0)perror("brightness");
}
static void pan(void){
 /* MSM DRM scans out the mapped buffer continuously. */
}
static void init_devices(void){
 lcd=open("/dev/graphics/fb0",O_RDWR);
 if(lcd<0||ioctl(lcd,FBIOGET_FSCREENINFO,&f)<0||ioctl(lcd,FBIOGET_VSCREENINFO,&v)<0)die("LCD");
 check(v.xres==PW&&v.yres==PH&&v.bits_per_pixel==32&&v.xoffset==0&&v.yoffset<=PH&&f.line_length>=PW*4&&f.line_length<=8192&&!(f.line_length%4)&&
 f.smem_len>=(PH+v.yoffset)*f.line_length&&f.smem_len<=67108864&&v.red.length==8&&v.green.length==8&&v.blue.length==8&&
 v.red.offset<=24&&v.green.offset<=24&&v.blue.offset<=24&&v.transp.offset<=24,"LCD layout");
 red=v.red.offset;green=v.green.offset;blue=v.blue.offset;
 check((red==16||red==0)&&green==8&&blue==16-red,"DRM format");
 alpha=0xff000000u;
 printf("Scanout offsets %d %d %d\n",red,green,blue);
 fb=mmap(NULL,f.smem_len,PROT_READ|PROT_WRITE,MAP_SHARED,lcd,0);
 if(fb==MAP_FAILED)die("mmap");
 fb+=v.yoffset*(f.line_length/4);
 ts=open("/dev/touch",O_RDONLY|O_NONBLOCK);
 char name[80]={0};
 if(ts<0||ioctl(ts,EVIOCGNAME(79),name)<0||strcmp(name,"max1187x_touchscreen_0")||
 ioctl(ts,EVIOCGABS(ABS_MT_POSITION_X),&ax)<0||ioctl(ts,EVIOCGABS(ABS_MT_POSITION_Y),&ay)<0)die("MAX1187X");
 check(ax.maximum>ax.minimum&&ay.maximum>ay.minimum,"input limits");
 bl=-1;
 if(bl<0 && fcntl(7,F_GETFD)!=-1 && ts!=7 && lcd!=7)bl=7;
 if(ioctl(lcd,FBIOBLANK,FB_BLANK_UNBLANK)<0)perror("unblank");
 brightness(2800);last_input=time(NULL);
 printf("LCD %ux%u, input %s, color offsets %u %u %u\n",v.xres,v.yres,name,v.red.offset,v.green.offset,v.blue.offset);
}
static int ceilscale(int n,int a,int b){return (n*a+b-1)/b;}
static void draw(int x,int y,int w,int h){
 check(x+w<=W&&y+h<=H&&w>0&&h>0,"X rectangle");
 rx(rect,(size_t)w*h*4);
 int top=ceilscale(x,WIDTH,W),end=ceilscale(x+w,WIDTH,W);
 int left=ceilscale(y,PW,H),right=ceilscale(y+h,PW,H);
 for(int py=top;py<end;py++){
  unsigned col=py*W/WIDTH-x;
  uint32_t *row=fb+(py+OFFSET)*(f.line_length/4);
  for(int px=left;px<right;px++)row[PW-1-px]=alpha|rect[(px*H/PW-y)*w+col];
 }
}
static void server(void){
 uint8_t h[12];rx(h,1);
 switch(h[0]){
 case 0:
  rx(h,3);int count=be16(h+1);
  for(int r=0;r<count;r++){
   rx(h,12);check(be32(h+8)==0,"raw encoding");
   draw(be16(h),be16(h+2),be16(h+4),be16(h+6));
  }
  if(count){pan();updates++;if(updates==1||updates%200==0)printf("LCD frames %d\n",updates);}
  request(1);break;
 case 1:rx(h,5);skip(6*be16(h+3));break;
 case 2:break;
 case 3:rx(h,7);skip(be32(h+3));break;
 default:check(0,"server opcode");
 }
}
struct ev32 {uint32_t sec,usec;uint16_t type,code;int32_t value;};
_Static_assert(sizeof(struct ev32)==16,"ARM evdev event");
static int clamp(int v,int limit){return v<0?0:v>=limit?limit-1:v;}
static int mx,my,button;
static void pointer(int down,int x,int y){
 uint8_t p[6]={5,down};
 set16(p+2,x);set16(p+4,y);
 tx(p,sizeof(p));mx=x;my=y;button=down;
 if(++packets==1||packets%100==0)printf("Pointer events %d\n",packets);
}
static void input(void){
 static int slot,px=-1,py=-1,touched,drop,mt;
 struct ev32 e[64];
 int len=read(ts,e,sizeof(e));
 if(len<0&&(errno==EINTR||errno==EAGAIN))return;
 if(len<=0)die("touch read");
 for(unsigned i=0;i<(unsigned)len/sizeof(*e);i++){
  int type=e[i].type,k=e[i].code,z=e[i].value;
  if(type==EV_ABS&&k==ABS_MT_SLOT)slot=z;
  if(type==EV_ABS&&!slot){
   if(k==ABS_MT_TRACKING_ID){if(z<0)drop=1;else drop=0;}
   if(k==ABS_MT_POSITION_X){px=z;touched=1;}
   if(k==ABS_MT_POSITION_Y){py=z;touched=1;}
  }
  if(type==EV_KEY&&k==BTN_TOUCH)drop=!z;
  if(type==EV_SYN&&k==SYN_MT_REPORT)mt=1;
  if(type!=EV_SYN||k!=SYN_REPORT)continue;
  if(mt&&!touched&&button)drop=1;
  if(touched&&px>=0&&py>=0){
    int x=clamp(((py-ay.minimum)*PH/(ay.maximum-ay.minimum)-OFFSET)*W/WIDTH,W);
    int y=clamp((ax.maximum-px)*H/(ax.maximum-ax.minimum),H);
    last_input=time(NULL);if(dim){brightness(2800);dim=0;}
    if(!button)pointer(0,x,y);
    pointer(1,x,y);
  }
  if(drop&&button)pointer(0,mx,my);
  drop=touched=mt=0;
 }
}
int main(int argc,char **argv){
 setvbuf(stdout,NULL,_IONBF,0);signal(SIGPIPE,SIG_IGN);
 check(argc==2,"socket path required");
 init_devices();
 int sock=open("/dev/null",O_RDONLY);
 if(sock<0)die("null");
 close(sock);
 /* Use only the user's private socket after opening the three local devices. */
 if(setgid(1000)<0||setuid(1000)<0)die("desktop uid");
 rfb_init(argv[1]);
 for(int i=0;i<PH;i++)if(i<OFFSET||i>=WIDTH+OFFSET){
  uint32_t *p=fb+i*(f.line_length/4);
  for(int j=0;j<PW;j++)p[j]=alpha;
 }
 struct pollfd p[2]={{.fd=s,.events=POLLIN},{.fd=ts,.events=POLLIN}};
 while(1){
  int n=poll(p,2,500);
  if(n<0&&errno==EINTR)continue;
  if(n<0)die("poll");
  if((p[0].revents|p[1].revents)&(POLLERR|POLLHUP|POLLNVAL))break;
  if(p[1].revents&POLLIN)input();
  if(p[0].revents&POLLIN)server();
  if(time(NULL)-last_input>240&&!dim){brightness(640);dim=1;}
 }
 return 0;
}
