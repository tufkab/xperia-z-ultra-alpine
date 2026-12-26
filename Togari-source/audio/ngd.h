// SPDX-License-Identifier: GPL-2.0-only
/* C6806 register mode. Caller holds the SLIMbus QMI vote and route mutex. */
#include <linux/module.h>
#include <linux/io.h>
#include <linux/ioport.h>
#include <linux/delay.h>
#include <linux/of.h>
#include <linux/unaligned.h>
#define SLIM 0xfe12f000
#define SZ 0x3000
#define RX BIT(30)
#define TX BIT(31)
#define ERR (BIT(25)|BIT(26)|BIT(27)|BIT(29))
static void __iomem *ngd;
static int recvmsg_slim(u8 *reply)
{
 int i;
 for(i=0;i<1600;i++){
  u32 flags=readl(ngd+0x14);
  if(flags&RX){
   int j, len;
   put_unaligned_le32(readl(ngd+0x70),reply);
   len=reply[0]&31;
   for(j=4;j<len;j+=4)put_unaligned_le32(readl(ngd+0x70+j),reply+j);
   writel(RX,ngd+0x18);
    pr_debug("taiko_id: RX %*ph\n",len,reply);
   return len;
  }
  if(flags&ERR){pr_debug("taiko_id: error %x\n",flags);writel(flags&ERR,ngd+0x18);return -EIO;}
  usleep_range(200,350);
 }
 return -ETIMEDOUT;
}
static int sendmsg_slim(const u8 *b)
{
 int n=b[0]&31,i;
 for(i=0;i<n;i+=4)writel(get_unaligned_le32(b+i),ngd+0x30+i);
 for(i=0;i<500;i++){
  u32 flags=readl(ngd+0x14);
  if(flags&ERR){pr_debug("taiko_id: TX error %x\n",flags);writel(flags&ERR,ngd+0x18);return -EIO;}
  if(flags&TX){writel(TX,ngd+0x18);return 0;}
  usleep_range(200,350);
 }
 return -ETIMEDOUT;
}
static u8 pgd,ifd;
static int identify(void)
{
 u8 answer[32]={};
 const u8 sat[8]={0xc7,1,0xff,0xd9,0xc5,1,1,0};
 u8 query[12]={0x4a,0xd,0xff,1,0,1,0xa0,0,0x17,2};
 u8 rd[8]={6,0x60,0,3,0x4b,0x80};
 int n,i;
 u8 addr=0;
 msleep(22);
 if (!(readl(ngd+4)&2) || (readl(ngd+0x14)&RX)){
 for(i=0;i<3;i++){
  n=recvmsg_slim(answer);
  if(n<0)return n;
  if(n>=3 && answer[0]>>5==6 && answer[1]==0)break;
 }
 if(i==3)return -ENODEV;
 if(sendmsg_slim(sat))return -EIO;
 }
 msleep(60);
 for(i=0;i<2;i++){
  query[3]=i+1;query[5]=1-i;
  if(sendmsg_slim(query))return -EIO;
  n=recvmsg_slim(answer);
  if(n<11 || answer[1]!=0x0e || answer[3]!=i+1 || memcmp(query+4,answer+4,6))continue;
  pr_debug("taiko_id: interface %u has logical address %x\n",1-i,answer[10]);
  if(!i)pgd=addr=answer[10];else ifd=answer[10];
 }
 if(!addr||addr==0xff)return -ENODEV;
 rd[2]=addr;
 if(sendmsg_slim(rd))return -EIO;
 n=recvmsg_slim(answer);
 if(n!=8||answer[1]!=0x64||answer[3]!=3)return -EIO;
 pr_debug("taiko_id: ID major=%04x minor=%04x\n",get_unaligned_le16(answer+6),get_unaligned_le16(answer+4));
 if(get_unaligned_le16(answer+6)!=0x102 || get_unaligned_le16(answer+4)!=1 || !ifd)return -ENODEV;
 return 0;
}
static u8 tag=4;
static int read8(u8 addr,u16 reg)
{
 u16 ec=((0x800+reg)<<4)|8;
 u8 b[8]={6,0x60,addr,++tag,ec,ec>>8},r[32]={};
 int n=sendmsg_slim(b);
 if(n)return n;
 n=recvmsg_slim(r);
 return n==5 && r[1]==0x64 && r[3]==tag?r[4]:-EIO;
}
static int wr(u8 addr,u16 reg,u8 val)
{
 u16 ec=((0x800+reg)<<4)|8;
 u8 b[8]={6,0x68,addr,ec,ec>>8,val};
 return sendmsg_slim(b);
}
static __maybe_unused int upd(u16 reg,u8 mask,u8 val)
{
 int v=read8(pgd,reg);
 if(v<0)return v;
 return wr(pgd,reg,(v&~mask)|(val&mask));
}
#define TRY(x) do{int err=(x);if(err<0){pr_err("tgpath: %s failed %d\n",#x,err);return err;}}while(0)
static int user_msg(u8 mc,u8 *data,int len,int idx)
{
 u8 buf[32]={0x40|(3+len),mc,255},rx[32]={};
 int n;
 data[idx]=++tag;
 memcpy(buf+3,data,len);
 TRY(sendmsg_slim(buf));
 n=recvmsg_slim(rx);
 if(n<5 || rx[1]!=0x25 || rx[3]!=tag || !(rx[4]&0x20)){
  pr_err("tgpath: mc=%x reply=%*ph\n",mc,clamp(n,0,31),rx);
  return -EIO;
 }
 return 0;
}
static int channels(bool tx,bool on)
{
 u8 reconfig[]={0,pgd};
 u8 def[]={pgd&31,0x24,0x20,0x83,0,tx?134:144,145};
 u8 rm[]={0x80|(pgd&31),0,tx?134:144,145};
 int i;
 if(on){
  for(i=0;i<(tx?1:2);i++){
   u8 port=tx?6:16+i;
   u8 connect[]={pgd,port,def[5+i],0};
   if(tx){
    TRY(wr(ifd,0x118,0x40));
    TRY(wr(ifd,0x119,0));
    TRY(wr(ifd,0x56,5));
   }else{
    TRY(wr(ifd,0x180+4*i,3));
    TRY(wr(ifd,0x40+i,5));
   }
   TRY(user_msg(tx?0x2c:0x2d,connect,4,3));
  }
  TRY(user_msg(0x21,def,tx?6:7,4));
 }else{
  TRY(user_msg(0x23,rm,tx?3:4,1));
 }
 TRY(user_msg(0x24,reconfig,2,0));
 pr_debug("tgpath: %s channels %s\n",tx?"capture":"playback",on?"active":"removed");
 return 0;
}
static int core_on(void){
 TRY(wr(pgd,0x88,4)); TRY(wr(pgd,0x80,0)); msleep(6);
 TRY(wr(pgd,0x80,3)); TRY(wr(pgd,0x88,3));
 pr_debug("tgpath: CDC=%x leakage=%x\n",read8(pgd,0x80),read8(pgd,0x88));
 return 0;
}
static void core_off(void){
 wr(pgd,0x88,7);wr(pgd,0x88,6);wr(pgd,0x88,14);wr(pgd,0x88,8);
}
