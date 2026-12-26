/* SPDX-License-Identifier: GPL-2.0-only
 * MSM8974 SLIMbus QMI v1 (0x301). Match the endpoint reported by QRTR
 * discovery at startup. Never access the NGD registers without a live vote.
 */
#include <linux/net.h>
#include <linux/qrtr.h>
#include <net/sock.h>
static unsigned int qport;
module_param(qport,uint,0444);
static struct socket *qs;
static int qmi_xfer(u16 txn,u16 cmd,u32 arg,bool select)
{
 u8 req[21]={0},rsp[64]={0};
 int len=select?21:14,rc;
 struct msghdr msg={};
 struct kvec v={req,len};
 put_unaligned_le16(txn,req+1);
 put_unaligned_le16(cmd,req+3);
 put_unaligned_le16(len-7,req+5);
 req[7]=1;req[8]=4;put_unaligned_le32(arg,req+10);
 if(select){req[14]=16;req[15]=4;req[17]=2;}
 rc=kernel_sendmsg(qs,&msg,&v,1,len);
 if(rc!=len)return rc<0?rc:-EIO;
 memset(&msg,0,sizeof(msg));v.iov_base=rsp;v.iov_len=sizeof(rsp);
 rc=kernel_recvmsg(qs,&msg,&v,1,sizeof(rsp),0);
 if(rc<14 || rsp[0]!=2 || get_unaligned_le16(rsp+1)!=txn ||
   get_unaligned_le16(rsp+3)!=cmd || rsp[7]!=2 ||
   get_unaligned_le16(rsp+8)!=4 || get_unaligned_le32(rsp+10))return rc<0?rc:-EIO;
 return 0;
}
static int vote(void)
{
 struct sockaddr_qrtr a={.sq_family=AF_QIPCRTR,.sq_node=5,.sq_port=qport};
 int rc=sock_create_kern(&init_net,AF_QIPCRTR,SOCK_DGRAM,0,&qs);
 if(rc)return rc;
 qs->sk->sk_rcvtimeo=msecs_to_jiffies(1000);
 qs->sk->sk_sndtimeo=msecs_to_jiffies(1000);
 rc=kernel_connect(qs,(struct sockaddr *)&a,sizeof(a),0);
 if(!rc)rc=qmi_xfer(1,32,0,true);
 if(!rc)rc=qmi_xfer(2,33,2,false);
 if(rc){sock_release(qs);qs=NULL;}
 return rc;
}
static void unvote(void)
{
 if(!qs)return;
 if(qmi_xfer(3,33,1,false))pr_warn("Togari: SLIMbus power release failed\n");
 sock_release(qs);qs=NULL;
}
