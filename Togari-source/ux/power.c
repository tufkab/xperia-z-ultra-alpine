/* C6806 power key. Suspend once after a short release, then discard
   the resume key events so a wake never sends the phone back to sleep. */
#include <unistd.h>
#include <sys/ioctl.h>
#include <sys/file.h>
#include <linux/input.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <poll.h>
#include <fcntl.h>
#include <string.h>
#include <time.h>
#include <errno.h>
struct ev {uint32_t sec,usec;uint16_t type,code;int32_t value;};
static long long now(void){struct timespec t;clock_gettime(CLOCK_BOOTTIME,&t);return 1000LL*t.tv_sec+t.tv_nsec/1000000;}
static int put(const char*path,const char *s){
 int f=open(path,O_WRONLY|O_CLOEXEC); if(f<0){perror(path);return -1;}
 int n=write(f,s,strlen(s));if(n<0)perror(path);close(f);return n==(int)strlen(s)?0:-1;
}
int main(int argc,char **argv){
 setvbuf(stdout,NULL,_IONBF,0);
 int lock=open("/run/togari-key.lock",O_WRONLY|O_CREAT,0600);
 if(lock<0||flock(lock,LOCK_EX|LOCK_NB))return 2;
 int fd=-1;char name[128],path[64];struct ev events[32];
 for(int i=0;i<30;i++){
  snprintf(path,sizeof(path),"/dev/input/event%d",i);fd=open(path,O_RDONLY|O_NONBLOCK);
  if(fd<0)continue;
  if(ioctl(fd,EVIOCGNAME(sizeof(name)),name)>0 && !strcmp(name,"pm8941_pwrkey"))break;
  close(fd);fd=-1;
 }
 if(fd<0)return 3;
 printf("Ready %s\n",name);
 long long down=0,ignore=0;
 struct pollfd p={.fd=fd,.events=POLLIN};
 for(;;){
  if(poll(&p,1,-1)<0){if(errno==EINTR)continue;return 4;}
  int n=read(fd,events,sizeof(events));if(n<=0)return 5;
  for(int i=0;i<n/(int)sizeof(struct ev);i++){
   struct ev e=events[i]; if(e.type!=EV_KEY||e.code!=KEY_POWER||now()<ignore)continue;
   if(e.value==1){down=now();continue;}
   if(e.value!=0||!down)continue;
   long long duration=now()-down;down=0;if(duration>1800)continue;
   sync();usleep(200000);
   if(argc>1&&!strcmp(argv[1],"trial") && put("/sys/class/rtc/rtc0/wakealarm","+45\n"))return 6;
   long long t=now();printf("suspend %lld\n",t);
   int rc=put("/sys/power/state","mem\n");
   printf("resumed after %lld ms, result %d\n",now()-t,rc);
   if(argc>1&&!strcmp(argv[1],"trial"))put("/sys/class/rtc/rtc0/wakealarm","0\n");
   ignore=now()+900;
   while(read(fd,events,sizeof(events))>0){}
   put("/sys/class/backlight/backlight/brightness","2800\n");
   break;
  }
 }
}
