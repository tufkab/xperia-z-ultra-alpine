/* Observe only the dedicated MAX1187X touch endpoint, not the key devices. */
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <linux/fb.h>
#include <linux/input.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <poll.h>

/* This legacy kernel exposes 32-bit seconds in its ARM evdev ABI. */
struct event32 { uint32_t sec,usec; uint16_t type,code; int32_t value; };
_Static_assert(sizeof(struct event32)==16,"evdev ABI");
static struct fb_fix_screeninfo f;
static struct fb_var_screeninfo v;
static int lcd=-1;
static uint8_t *screen;
static void framebuffer(void){
    int fd=open("/dev/graphics/fb0",O_RDWR);
    if(fd<0 || ioctl(fd,FBIOGET_FSCREENINFO,&f)<0 || ioctl(fd,FBIOGET_VSCREENINFO,&v)<0)return;
    if(v.xres!=1080 || v.yres!=1920 || v.xoffset || v.yoffset>1920 ||
       (v.bits_per_pixel!=16 && v.bits_per_pixel!=32) || v.xres_virtual<1080 ||
       v.yres_virtual<v.yoffset+1920 || f.line_length<1080*(v.bits_per_pixel/8) ||
       f.line_length>8192 || f.smem_len<(v.yoffset+1920)*f.line_length ||
       f.smem_len>67108864 || f.type!=FB_TYPE_PACKED_PIXELS || f.visual!=FB_VISUAL_TRUECOLOR)return;
    screen=mmap(NULL,f.smem_len,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    if(screen==MAP_FAILED)return;
    lcd=fd;
    v.activate=FB_ACTIVATE_VBL;
}
static void dot(int x,int y){
    if(lcd<0)return;
    unsigned bytes=v.bits_per_pixel/8;
    for(int j=-18;j<=18;j++)for(int i=-18;i<=18;i++){
        int r=i*i+j*j;
        if(r>324 || x+i<0 || x+i>=1080 || y+j<0 || y+j>=1920)continue;
        uint8_t *q=screen+((unsigned)(y+j)+v.yoffset)*f.line_length+(unsigned)(x+i)*bytes;
        memset(q,r<210?255:0,bytes);
    }
}
static int scale(int value,const struct input_absinfo *a,int top){
    if(value<=a->minimum)return 0;
    if(value>=a->maximum)return top;
    return (int)(((int64_t)value-a->minimum)*top/((int64_t)a->maximum-a->minimum));
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    int fd=open("/dev/touch",O_RDONLY|O_NONBLOCK);
    char name[128]={};
    if(fd<0 || ioctl(fd,EVIOCGNAME(sizeof(name)-1),name)<0 || strcmp(name,"max1187x_touchscreen_0")){
        puts("Touch endpoint unavailable");return 1;
    }
    struct input_absinfo ax,ay;
    int cx=ABS_MT_POSITION_X, cy=ABS_MT_POSITION_Y;
    if(ioctl(fd,EVIOCGABS(cx),&ax)<0 || ioctl(fd,EVIOCGABS(cy),&ay)<0){
       cx=ABS_X; cy=ABS_Y;
       if(ioctl(fd,EVIOCGABS(cx),&ax)<0 || ioctl(fd,EVIOCGABS(cy),&ay)<0)return 2;
    }
    if(ax.maximum<=ax.minimum || ay.maximum<=ay.minimum)return 3;
    framebuffer();
    printf("Touch ready %s X %d..%d Y %d..%d drawable %d\n",name,ax.minimum,ax.maximum,ay.minimum,ay.maximum,lcd>=0);
    int slot=0,x=-1,y=-1,changed=0,ox=-1,oy=-1,frames=0,regions=0;
    unsigned t=0;
    while(1){
        struct event32 events[64];
        struct pollfd p={.fd=fd,.events=POLLIN};
        int ret=poll(&p,1,1000);
        if(ret<0 && errno==EINTR)continue;
        if(ret<0 || (ret>0 && !(p.revents&POLLIN)))break;
        if(!ret){ox=oy=-1;continue;}
        int n=read(fd,events,sizeof(events));
        if(n<0 && (errno==EAGAIN || errno==EINTR))continue;
        if(n<=0 || n%sizeof(events[0]))break;
        for(unsigned i=0;i<(unsigned)n/sizeof(events[0]);i++){
            struct event32 e=events[i];
            if(e.type==EV_ABS && e.code==ABS_MT_SLOT)slot=e.value;
            if(!slot && e.type==EV_ABS){
                if(e.code==ABS_MT_TRACKING_ID && e.value<0)ox=oy=-1;
                if(e.code==cx){x=scale(e.value,&ax,1079);changed=1;}
                if(e.code==cy){y=scale(e.value,&ay,1919);changed=1;}
            }
            if(e.type==EV_SYN && e.code==SYN_REPORT && changed && x>=0 && y>=0){
                changed=0;frames++;
                regions|=1<<((x>=540)+2*(y>=960));
                if(ox>=0 && (x-ox)*(x-ox)+(y-oy)*(y-oy)<320*320){
                    for(int k=1;k<8;k++)dot(ox+(x-ox)*k/8,oy+(y-oy)*k/8);
                }
                dot(x,y);ox=x;oy=y;
                if(lcd>=0 && ioctl(lcd,FBIOPAN_DISPLAY,&v)<0 && frames==1)perror("touch pan");
                if(frames<=2 || frames%20==0 || e.sec!=t){
                    printf("Touch frames %d quadrants %x\n",frames,regions);t=e.sec;
                }
            }
        }
    }
    return 0;
}
