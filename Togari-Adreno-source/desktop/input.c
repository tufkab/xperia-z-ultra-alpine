/* C6806 input and orientation for direct Xorg, no framebuffer copies. */
#include <dlfcn.h>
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

enum { PW=1080, PH=1920 };
static int W=PH,H=PW,angle=1;
#include <math.h>
#include <grp.h>
#include <sys/wait.h>
static int accel[3]={-1,-1,-1};
static long long ms(void){struct timespec t;clock_gettime(CLOCK_BOOTTIME,&t);return t.tv_sec*1000LL+t.tv_nsec/1000000;}

static int ts,bl,packets;
static time_t last_input;
static int dim;
static struct input_absinfo ax,ay;
static void *display;
static int (*motion)(void *,int,int,int,unsigned long);
static int (*click)(void *,unsigned int,int,unsigned long);
static int (*flush)(void *);
static void die(const char *msg){perror(msg);exit(1);}
static void check(int yes,const char *msg){if(!yes){fprintf(stderr,"Failed %s\n",msg);exit(1);}}
static void brightness(int level){
 if(bl<0)return;
 char b[16];int len=snprintf(b,sizeof(b),"%d\n",level);
 lseek(bl,0,SEEK_SET);if(write(bl,b,len)<0)perror("brightness");
}

static void init_devices(void){
 ts=open("/dev/touch",O_RDONLY|O_NONBLOCK);
 char name[80]={0};
 if(ts<0||ioctl(ts,EVIOCGNAME(79),name)<0||strcmp(name,"max1187x_touchscreen_0")||
 ioctl(ts,EVIOCGABS(ABS_MT_POSITION_X),&ax)<0||ioctl(ts,EVIOCGABS(ABS_MT_POSITION_Y),&ay)<0)die("MAX1187X");
 check(ax.maximum>ax.minimum&&ay.maximum>ay.minimum,"input limits");

 bl=open("/sys/class/backlight/backlight/brightness",O_WRONLY|O_CLOEXEC);
 brightness(2800);last_input=time(NULL);
}
struct ev32 {uint32_t sec,usec;uint16_t type,code;int32_t value;};
_Static_assert(sizeof(struct ev32)==16,"ARM evdev event");
static int clamp(int v,int limit){return v<0?0:v>=limit?limit-1:v;}
static int mx,my,button;

static void pointer(int down,int x,int y){
 if(!button||mx!=x||my!=y)motion(display,0,x,y,0);
 if(button!=down)click(display,1,down,0);
 flush(display);mx=x;my=y;button=down;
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
    int a=clamp((px-ax.minimum)*(PW-1)/(ax.maximum-ax.minimum),PW);
    int b=clamp((py-ay.minimum)*(PH-1)/(ay.maximum-ay.minimum),PH);
    int x,y;
    switch(angle){
    case 0:x=a;y=b;break;
    case 1:x=b;y=PW-1-a;break;
    case 2:x=PW-1-a;y=PH-1-b;break;
    default:x=PH-1-b;y=a;break;
    }
    last_input=time(NULL);if(dim){brightness(2800);dim=0;}
    if(!button)pointer(0,x,y);
    pointer(1,x,y);
  }
  if(drop&&button)pointer(0,mx,my);
  drop=touched=mt=0;
 }
}
static int sample(int fd, int* v){
 char buf[48];if(fd<0)return -1;
 if(lseek(fd,0,SEEK_SET)<0)return -1;
 ssize_t len=read(fd,buf,sizeof(buf)-1);if(len<1)return -1;
 buf[len]=0;*v=atoi(buf);return 0;
}
static int orientation(void){

 int cfg=open("/run/user/1000/togari-angle",O_RDONLY|O_CLOEXEC|O_NONBLOCK|O_NOFOLLOW);
 if(cfg>=0){
  char c;int n=read(cfg,&c,1);close(cfg);
  if(n==1&&c>='0'&&c<='3')return c-'0';
 }
 int x,y,z;
 if(sample(accel[0],&x)||sample(accel[1],&y)||sample(accel[2],&z))return angle;
 if(abs(x)<16&&abs(y)<16)return angle;
 if(abs(z)*10>11*(abs(x)>abs(y)?abs(x):abs(y)))return angle;
 if(abs(x)*10>abs(y)*14)return x>0?0:2;
 if(abs(y)*10>abs(x)*14)return y>0?1:3;
 return angle;
}

static int rotate(int dest){
 const char *turns[]={"normal","right","inverted","left"};
 char cmd[128];
 snprintf(cmd,sizeof(cmd),"xrandr --output DSI-1 --rotate %s --dpi 154",turns[dest]);
 if(system(cmd)!=0){fprintf(stderr,"Failed to rotate Xorg\n");return -1;}
 angle=dest;W=angle&1?PH:PW;H=angle&1?PW:PH;
 printf("Rotation %d  X %dx%d\n",angle,W,H);return 0;
}
int main(void){
 setvbuf(stdout,NULL,_IONBF,0);
 init_devices();
 for(int i=0;i<12;i++){
  char path[160];
  snprintf(path,sizeof(path),"/sys/bus/iio/devices/iio:device%d/in_accel_x_raw",i);
  if(access(path,R_OK))continue;
  for(int k=0;k<3;k++){
   snprintf(path,sizeof(path),"/sys/bus/iio/devices/iio:device%d/in_accel_%c_raw",i,'x'+k);
   accel[k]=open(path,O_RDONLY|O_CLOEXEC);
  }
  printf("Accelerometer IIO %d\n",i);break;
 }

 fcntl(ts,F_SETFD,FD_CLOEXEC);
 if(setgroups(0,NULL)<0||setgid(1000)<0||setuid(1000)<0)die("desktop uid");
 void *x=dlopen("libX11.so.6",RTLD_NOW|RTLD_GLOBAL);
 void *xt=dlopen("libXtst.so.6",RTLD_NOW);
 check(x&&xt,"Xlib and XTest");
 void *(*openx)(const char *)=dlsym(x,"XOpenDisplay");
 motion=dlsym(xt,"XTestFakeMotionEvent");click=dlsym(xt,"XTestFakeButtonEvent");flush=dlsym(x,"XFlush");
 check(openx&&motion&&click&&flush,"XTest functions");
 check((display=openx(NULL))!=NULL,"X authorization");
 if(rotate(orientation())<0)return 2;
 struct pollfd p={.fd=ts,.events=POLLIN};
 int pending=angle;long long since=ms(),next=ms()+300,last=ms();
 while(1){
  int n=poll(&p,1,230);
  if(n<0&&errno==EINTR)continue;
  if(n<0)die("poll");
  if(p.revents&(POLLERR|POLLHUP|POLLNVAL))break;
  if(p.revents&POLLIN)input();
  long long now=ms();
  if(now-last>2400){last_input=time(NULL);dim=0;brightness(2800);}
  last=now;
  if(now>=next){
   next=now+220;
   int dest=orientation();
   if(button||pending!=dest){pending=dest;since=now;}
   if(pending!=angle&&!button&&now-since>=500){rotate(pending);since=ms();}
  }
  if(time(NULL)-last_input>240&&!dim){brightness(640);dim=1;}
 }
 return 0;
}
