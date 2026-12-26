/* Togari LCD smoke test. Open only the primary display, never a disk. */
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <linux/fb.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <unistd.h>

static uint32_t channel(unsigned v, struct fb_bitfield f){
    if (!f.length || f.length>8 || f.offset+f.length>32) return 0;
    return (uint32_t)(v>>(8-f.length))<<f.offset;
}
int main(void) {
    setvbuf(stdout,NULL,_IONBF,0);
    int fd=open("/dev/graphics/fb0",O_RDWR);
    struct fb_fix_screeninfo f={0};
    struct fb_var_screeninfo v={0};
    if (fd<0 || ioctl(fd,FBIOGET_FSCREENINFO,&f)<0 || ioctl(fd,FBIOGET_VSCREENINFO,&v)<0) {
        perror("framebuffer");return 1;
    }
    printf("%.16s %ux%u at %u bpp, virtual %ux%u, stride %u\n",f.id,v.xres,v.yres,v.bits_per_pixel,v.xres_virtual,v.yres_virtual,f.line_length);
    unsigned b=v.bits_per_pixel/8;
    if (v.xres!=1080 || v.yres!=1920 || v.xoffset || v.yoffset>1920 ||
        (v.bits_per_pixel!=16 && v.bits_per_pixel!=32) || v.xres_virtual<v.xres ||
        v.yres_virtual<v.yoffset+v.yres || f.line_length<1080*b || f.line_length>8192 ||
        f.smem_len<(v.yoffset+1920)*f.line_length || f.smem_len>67108864 ||
        f.type!=FB_TYPE_PACKED_PIXELS || f.visual!=FB_VISUAL_TRUECOLOR) {
        puts("Unexpected display layout. No graphics written.");return 2;
    }
    if(ioctl(fd, FBIOBLANK,FB_BLANK_UNBLANK)<0)perror("FBIOBLANK");
    uint8_t *p=mmap(0,f.smem_len,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    if (p==MAP_FAILED){perror("mapping display");return 3;}
    unsigned colors[]={0x071b31,0x5ce4bb,0xff665d,0x55d578,0x549eff,0xf5f7ea};
    for(unsigned y=0;y<1920;y++)for(unsigned x=0;x<1080;x++){
        int dx=(int)x-540, dy=(int)y-960, r=dx*dx+dy*dy;
        unsigned c=colors[0];
        if(x%120<2 || y%120<2)c=0x193e54;
        if(x<10 || y<10 || x>=1070 || y>=1910 || (r<388*388 && r>380*380))c=colors[1];
        if(y>=870 && y<1050 && x>=240 && x<840)c=colors[2+(x-240)/150];
        if(y>=1120 && y<1160 && x>=240 && x<840)c=((x-240)*255/599)*0x010101u;
        uint32_t word=channel(c>>16,v.red)|channel((c>>8)&255,v.green)|channel(c&255,v.blue)|channel(255,v.transp);
        uint8_t *q=p+(y+v.yoffset)*f.line_length+x*b;
        for(unsigned t=0;t<b;t++)q[t]=(uint8_t)(word>>(8*t));
    }
    v.activate=FB_ACTIVATE_VBL;
    if(ioctl(fd,FBIOPAN_DISPLAY,&v)<0)perror("FBIOPAN_DISPLAY");
    else puts("Frame submitted. Check the screen for a mint circle and four color bars.");
    /* The Sony driver's last-close path can blank an otherwise valid frame.
       Keep the descriptor for the rest of this RAM boot. */
    puts("LCD descriptor retained");
    while(1) pause();
}
