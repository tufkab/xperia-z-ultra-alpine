/* Togari Remote 2. One physically approved USB session. No shell or saved pairing. */
#define _DEFAULT_SOURCE
#include <ctype.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <termios.h>
#include <sys/file.h>
#include <sys/resource.h>
#include <stdint.h>
#include <stdlib.h>
static unsigned char held[65536], buttons[8];
static volatile sig_atomic_t quit;
static void stop(int sig){(void)sig;quit=1;}
#ifdef MOCK
static int64_t now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (int64_t)t.tv_sec*1000+t.tv_nsec/1000000;}
#else
extern int64_t g_get_monotonic_time(void);
static int64_t now(void){return g_get_monotonic_time()/1000;}
#endif
#ifdef MOCK
static int confirm(const char *pin){return !strcmp(pin,"012345");}
static int setup(void){return 1;}
static unsigned lookup(unsigned k){return k%250+1;}
static void inject(char op,int a,int b){printf("%c %d %d\n",op,a,b);fflush(stdout);}
#else
/* Stable C ABI declarations. Link to the actual target libraries from Alpine. */
extern void *XOpenDisplay(const char*);
extern unsigned char XKeysymToKeycode(void*,unsigned long);
extern int XFlush(void*), XSync(void*,int);
extern int XTestFakeKeyEvent(void*,unsigned,int,unsigned long);
extern int XTestFakeButtonEvent(void*,unsigned,int,unsigned long);
extern int XTestFakeRelativeMotionEvent(void*,int,int,unsigned long);
extern int XTestQueryExtension(void*,int*,int*,int*,int*);
extern int gtk_init_check(int*,char***);
extern void *gtk_message_dialog_new(void*,int,int,int,const char*,...);
extern void *gtk_dialog_add_button(void*,const char*,int);
extern int gtk_dialog_run(void*);
extern void gtk_dialog_set_default_response(void*,int),gtk_widget_destroy(void*),gtk_dialog_response(void*,int);
extern unsigned g_timeout_add(unsigned,int(*)(void*),void*);
extern int g_source_remove(unsigned);
static void *display;
static int cancel(void *d){gtk_dialog_response(d,-6);return 1;}
static int confirm(const char *pin){
 void *d=gtk_message_dialog_new(NULL,1,2,0,"Allow keyboard and mouse control?\n\nCheck the Mac shows %s. Only approve a trusted USB cable and Mac.",pin);
 gtk_dialog_add_button(d,"Deny",-6);gtk_dialog_add_button(d,"Allow once",-5);
 gtk_dialog_set_default_response(d,-6);
 unsigned timer=g_timeout_add(20000,cancel,d);
 int ok=gtk_dialog_run(d)==-5;g_source_remove(timer);gtk_widget_destroy(d);return ok;
}
static int setup(void){
 int a,b,c,d;
 return getuid()!=0 && geteuid()==getuid() && gtk_init_check(NULL,NULL) &&
        (display=XOpenDisplay(NULL)) && XTestQueryExtension(display,&a,&b,&c,&d);
}
static unsigned lookup(unsigned k){return XKeysymToKeycode(display,k);}
static void inject(char op,int a,int b){
 if(op=='B')XTestFakeButtonEvent(display,a,b,0);
 if(op=='M')XTestFakeRelativeMotionEvent(display,a,b,0);
 if(op=='K')XTestFakeKeyEvent(display,a,b,0);
 XFlush(display);
}
#endif
static void reset(void){
 for(int i=1;i<65536;i++)if(held[i]){inject('K',held[i],0);held[i]=0;}
 for(int i=1;i<=7;i++)if(buttons[i]){inject('B',i,0);buttons[i]=0;}
#ifndef MOCK
 XSync(display,0);
#endif
}
static int sendline(int fd,const char*s){return write(fd,s,strlen(s))==(ssize_t)strlen(s);}
static int line(int fd,char *out,int64_t until){
 for(int i=0;i<40&&!quit;i++){
   int left=(int)(until-now());struct pollfd p={fd,POLLIN,0};
   if(left<=0||poll(&p,1,left)!=1||!(p.revents&POLLIN)||read(fd,out+i,1)!=1)return 0;
   if(out[i]=='\n'){out[i]=0;return 1;}
   if(out[i]<' '||out[i]>'~')return 0;
 }
 return 0;
}
static int run(int fd){
 char s[41],op,extra;int a,b;
 if(!sendline(fd,"TOGARI-PAD-2\n")||!line(fd,s,now()+5000)||strlen(s)!=12||
    strncmp(s,"OFFER ",6)||strspn(s+6,"0123456789")!=6||!confirm(s+6)||quit)return 1;
 /* Discard anything queued while the prompt was visible. */
#ifndef MOCK
 if(tcflush(fd,TCIFLUSH))return 1;
#endif
 if(!sendline(fd,"ACCEPT\n")||!line(fd,s,now()+2500)||strcmp(s,"BEGIN"))return 1;
 if(!sendline(fd,"READY\n"))return 1;
 int64_t end=now()+3500;
 while(line(fd,s,end)){
   if(sscanf(s,"#%c %6d %6d%c",&op,&a,&b,&extra)!=3)break;
   if(op=='P'&&!a&&!b){if(!sendline(fd,"P\n"))break;end=now()+3500;}
   else if(op=='R'&&!a&&!b)reset();
   else if(op=='M'&&abs(a)<=2048&&abs(b)<=2048)inject(op,a,b);
   else if(op=='B'&&a>=1&&a<=7&&(b==0||b==1)){
     if(buttons[a]!=b){inject(op,a,b);buttons[a]=b;}
   }else if(op=='K'&&a>=1&&a<=65535&&(b==0||b==1)){
     if(b&&!held[a]){unsigned k=lookup(a);if(k){held[a]=k;inject(op,k,1);}}
     if(!b&&held[a]){inject(op,held[a],0);held[a]=0;}
   }else break;
 }
 reset();sendline(fd,"RELEASED\n");return 0;
}
int main(void){
 struct rlimit zero={0,0};setrlimit(RLIMIT_CORE,&zero);
 signal(SIGPIPE,SIG_IGN);signal(SIGTERM,stop);signal(SIGHUP,stop);signal(SIGINT,stop);
 if(!setup())return 2;
#ifdef MOCK
 return run(atoi(getenv("MOCK_FD")));
#else
 int fd=open("/dev/ttyGS0",O_RDWR|O_NOCTTY|O_NONBLOCK|O_CLOEXEC);
 struct termios t;
 if(fd<0||flock(fd,LOCK_EX|LOCK_NB)||tcgetattr(fd,&t))return 3;
 cfmakeraw(&t);t.c_cflag|=CLOCAL|CREAD;
 if(tcsetattr(fd,TCSANOW,&t)||tcflush(fd,TCIOFLUSH))return 4;
 /* The user starts this app on the phone after opening the Mac side. */
 int status=run(fd);close(fd);return status;
#endif
}
