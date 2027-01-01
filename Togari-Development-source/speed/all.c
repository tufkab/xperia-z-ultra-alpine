#define _GNU_SOURCE
#include <linux/perf_event.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include <time.h>
#include <sched.h>
#include <stdio.h>
#include <unistd.h>
#include <stdint.h>
#include <errno.h>
static uint64_t ns(clockid_t which){
 struct timespec t; clock_gettime(which,&t);
 return (uint64_t)t.tv_sec*1000000000ULL+t.tv_nsec;
}
#include <sys/wait.h>
int main(void){
 for (int n=0;n<4;n++) {
  pid_t pid=fork(); if (pid<0) return 8; if(!pid){
 int core=n;
  cpu_set_t mask; CPU_ZERO(&mask); CPU_SET(core,&mask);
  if(sched_setaffinity(0,sizeof(mask),&mask)<0){perror("affinity");return 1;}
  struct perf_event_attr a={.type=PERF_TYPE_HARDWARE,.size=sizeof(a),.config=PERF_COUNT_HW_CPU_CYCLES,.disabled=1,.exclude_hv=1,.exclude_kernel=1};
  int fd=syscall(SYS_perf_event_open,&a,0,-1,-1,0);
  if(fd<0){perror("cycles"); return 2;}
  for (int n=0;n<4;n++){
   if(ioctl(fd,PERF_EVENT_IOC_RESET,0)||ioctl(fd,PERF_EVENT_IOC_ENABLE,0))return 3;
   uint64_t t=ns(CLOCK_THREAD_CPUTIME_ID),w=ns(CLOCK_MONOTONIC),cycles=0;
   unsigned iter=0;
   do {
    unsigned count=1000000;
    __asm__ volatile("1: subs %0, %0, #1\n bne 1b\n" : "+r"(count)::"cc");
    iter++;
   } while(ns(CLOCK_MONOTONIC)-w<180000000);
   t=ns(CLOCK_THREAD_CPUTIME_ID)-t;
   if(ioctl(fd,PERF_EVENT_IOC_DISABLE,0)||read(fd,&cycles,sizeof(cycles))!=sizeof(cycles))return 4;
   printf("core %d pass %d: %llu cycles, %llu us scheduled, %.1f MHz, %.2f cycles/iteration\n",core,n+1,(unsigned long long)cycles,(unsigned long long)t/1000,cycles*1000.0/t,cycles/(iter*1.0e6));
  }
  close(fd);return 0;
 }
 }
 for(int i=0;i<4;i++){int status;if(wait(&status)<0 || status)return 9;}
 return 0;
}
