// SPDX-License-Identifier: GPL-2.0-only
/* Sony C6806 PCM for the MSM8974 Q6 and WCD9320 rev2. */
#include <linux/module.h>
#include <linux/platform_device.h>
#include <linux/of.h>
#include <linux/gpio/consumer.h>
#include <linux/dma-mapping.h>
#include <linux/soc/qcom/apr.h>
#include <sound/core.h>
#include <sound/pcm.h>
#include <sound/pcm_params.h>
#include "q6asm.h"
#include "q6core.h"
#include "q6afe.h"
#include "q6adm.h"
#include "ngd.h"
#include "vote.h"
#include "analog.h"
#define PERIOD 4096
#define BLOCKS 4
struct stream {
 struct snd_pcm_substream *ss;
 struct audio_client *ac;
 struct q6afe_port *port;
 struct q6copp *copp;
 bool powered,linked,started,mapped,opened,running,audible;
 unsigned int pos;
 struct work_struct gate;
};
struct togari {
 struct device *dev;
 struct device afe,adm;
 struct gpio_desc *reset;
 void __iomem *base;
 struct snd_pcm *pcm;
 int users;
 struct stream sides[2];
};
static DEFINE_MUTEX(routes);
static int power_up(struct togari *t)
{
 int rc;
 if(t->users){t->users++;return 0;}
 gpiod_set_value_cansleep(t->reset,1);msleep(23);
 gpiod_set_value_cansleep(t->reset,0);msleep(23);
 rc=vote();
 if(rc)goto reset;
 msleep(80);
 ngd=t->base+0x1000;
 rc=-EBUSY;
 if(readl(t->base)!=0x1010000 || readl(ngd) || readl(ngd+0x10)){dev_warn(t->dev,"NGD busy %x cfg %x mask %x\n",readl(t->base),readl(ngd),readl(ngd+0x10));goto release;}
 pgd=ifd=0;tag=4;
 writel(1,ngd);
 rc=identify();
 if(rc)goto disable;
 rc=core_on();
 if(rc)goto disable;
 rc=clockon();
 if(rc)goto down;
 rc=analog();
 if(!rc)rc=spk_setup();
 if(!rc){t->users=1;return 0;}
 mute();clk_disable_unprepare(mclk);clk_put(mclk);restore();
down:
 core_off();
disable:
 writel(0,ngd);readl(ngd);
release:
 unvote();
reset:
 gpiod_set_value_cansleep(t->reset,1);
 return rc;
}
static void power_down(struct togari *t)
{
 if(--t->users)return;
 mute();clk_disable_unprepare(mclk);clk_put(mclk);restore();core_off();
 writel(0,ngd);readl(ngd);unvote();gpiod_set_value_cansleep(t->reset,1);
}
static int gate_update(struct stream *s,bool on)
{
 int rc=0;
 if(!s->powered||s->audible==on)return 0;
 if(s->ss->stream){
  if(on){rc=mic_on();if(rc)mic_off();}
  else mic_off();
 }else{
  if(on && (read8(pgd,0x1e0)!=0x14||read8(pgd,0x2e7)!=0xf0))return -EIO;
  rc=upd(0x1df,0x80,on?0x80:0);
 }
 if(!rc)s->audible=on;
 return rc;
}
static void gate_worker(struct work_struct *work)
{
 struct stream *s=container_of(work,struct stream,gate);
 mutex_lock(&routes);
 if(gate_update(s,READ_ONCE(s->running)))pr_err("Togari: codec gate failed\n");
 mutex_unlock(&routes);
}
static void callback(u32 op,u32 token,void *payload,void *priv)
{
 struct stream *s=priv;
 if(!READ_ONCE(s->running))return;
 if(op==ASM_CLIENT_EVENT_CMD_RUN_DONE){
  if(!s->ss->stream)q6asm_write_async(s->ac,1,PERIOD,0,0,0);
  return;
 }
 if(op!=ASM_CLIENT_EVENT_DATA_READ_DONE&&op!=ASM_CLIENT_EVENT_DATA_WRITE_DONE)return;
 WRITE_ONCE(s->pos,(s->pos+1)%BLOCKS);
 snd_pcm_period_elapsed(s->ss);
 if(!READ_ONCE(s->running))return;
 if(s->ss->stream)q6asm_read(s->ac,1);
 else q6asm_write_async(s->ac,1,PERIOD,0,0,0);
}
static int teardown(struct snd_pcm_substream *ss)
{
 struct togari *t=snd_pcm_substream_chip(ss);
 int tx=ss->stream;
 struct stream *s=&t->sides[tx];
 WRITE_ONCE(s->running,false);
 cancel_work_sync(&s->gate);
 mutex_lock(&routes);
 gate_update(s,false);
 if(s->opened){q6asm_cmd(s->ac,1,CMD_CLOSE);s->opened=false;}
 if(s->copp){q6adm_close(&t->adm,s->copp);s->copp=NULL;}
 if(s->mapped){q6asm_unmap_memory_regions(tx,s->ac);s->mapped=false;}
 if(s->ac){q6asm_audio_client_free(s->ac);s->ac=NULL;}
 if(s->started){q6afe_port_stop(s->port);s->started=false;}
 if(s->linked){channels(tx,false);s->linked=false;}
 if(s->port){q6afe_port_put(s->port);s->port=NULL;}
 if(s->powered){power_down(t);s->powered=false;s->audible=false;}
 mutex_unlock(&routes);
 return 0;
}
static int prepare(struct snd_pcm_substream *ss)
{
 struct togari *t=snd_pcm_substream_chip(ss);
 int tx=ss->stream,pid=tx?3:2,ch=tx?1:2,path=tx?ADM_PATH_LIVE_REC:ADM_PATH_PLAYBACK;
 struct stream *s=&t->sides[tx];
 struct q6afe_slim_cfg cfg={.sample_rate=48000,.bit_width=16,.num_channels=ch,.ch_mapping={tx?134:144,145}};
 struct route_payload map={.num_copps=1};
 int rc;
 teardown(ss);
 mutex_lock(&routes);
 s->ss=ss;s->pos=0;
 rc=power_up(t);if(rc)goto error;
 s->powered=true;
 s->port=q6afe_port_get_from_id(&t->afe,pid);
 if(IS_ERR_OR_NULL(s->port)){s->port=NULL;rc=-ENODEV;goto error;}
 q6afe_slim_port_prepare(s->port,&cfg);
 rc=channels(tx,true);if(rc)goto error;
 s->linked=true;
 rc=q6afe_port_start(s->port);if(rc)goto error;
 s->started=true;
 s->ac=q6asm_audio_client_alloc(t->dev,callback,s,tx,LEGACY_PCM_MODE);
 if(IS_ERR_OR_NULL(s->ac)){s->ac=NULL;rc=-ENODEV;goto error;}
 rc=q6asm_map_memory_regions(tx,s->ac,ss->runtime->dma_addr,PERIOD,BLOCKS);
 if(rc<0)goto error;
 s->mapped=true;
 rc=tx?q6asm_open_read(s->ac,1,0,16):q6asm_open_write(s->ac,1,0,0,16,false);
 if(rc<0)goto error;
 s->opened=true;
 s->copp=q6adm_open(&t->adm,pid,path,48000,ch,NULL_COPP_TOPOLOGY,0,16,0,0);
 if(IS_ERR_OR_NULL(s->copp)){s->copp=NULL;rc=-ENODEV;goto error;}
 map.port_id[0]=pid;map.copp_idx[0]=q6adm_get_copp_id(s->copp);
 map.session_id=q6asm_get_session_id(s->ac);
 rc=q6adm_matrix_map(&t->adm,path,map,0);if(rc<0)goto error;
 rc=tx?q6asm_enc_cfg_blk_pcm_format_support(s->ac,1,48000,ch,16):q6asm_media_format_block_multi_ch_pcm(s->ac,1,48000,ch,NULL,16);
 if(rc<0)goto error;
 if(tx)for(int i=0;i<BLOCKS;i++){rc=q6asm_read(s->ac,1);if(rc<0)goto error;}
 mutex_unlock(&routes);
 return 0;
error:
 dev_err(t->dev,"Togari: prepare direction %d failed %d\n",tx,rc);
 mutex_unlock(&routes);
 teardown(ss);
 return rc;
}
static int trigger(struct snd_pcm_substream *ss,int cmd)
{
 struct togari *t=snd_pcm_substream_chip(ss);
 struct stream *s=&t->sides[ss->stream];
 int rc=0;
 if(!s->opened)return -EIO;
 switch(cmd){
 case SNDRV_PCM_TRIGGER_START:
  WRITE_ONCE(s->running,true);
  rc=q6asm_run_nowait(s->ac,1,0,0,0);
  if(rc<0)WRITE_ONCE(s->running,false);
  break;
 case SNDRV_PCM_TRIGGER_STOP:
 case SNDRV_PCM_TRIGGER_SUSPEND:
  WRITE_ONCE(s->running,false);
  q6asm_cmd_nowait(s->ac,1,CMD_PAUSE);
  break;
 default:return -EINVAL;
 }
 schedule_work(&s->gate);
 return rc<0?rc:0;
}
static snd_pcm_uframes_t position(struct snd_pcm_substream *ss)
{
 struct togari *t=snd_pcm_substream_chip(ss);
 return READ_ONCE(t->sides[ss->stream].pos)*ss->runtime->period_size;
}
static int pcm_open(struct snd_pcm_substream *ss){
 unsigned int ch=ss->stream?1:2;
 ss->runtime->hw=(struct snd_pcm_hardware){
 .info=SNDRV_PCM_INFO_INTERLEAVED|SNDRV_PCM_INFO_BLOCK_TRANSFER|SNDRV_PCM_INFO_BATCH,
 .formats=SNDRV_PCM_FMTBIT_S16_LE,.rates=SNDRV_PCM_RATE_48000,
 .rate_min=48000,.rate_max=48000,.channels_min=ch,.channels_max=ch,
 .period_bytes_min=PERIOD,.period_bytes_max=PERIOD,.periods_min=BLOCKS,.periods_max=BLOCKS,
 .buffer_bytes_max=PERIOD*BLOCKS};
 return 0;
}
static const struct snd_pcm_ops ops={.open=pcm_open,.close=teardown,.ioctl=snd_pcm_lib_ioctl,.hw_free=teardown,.prepare=prepare,.trigger=trigger,.pointer=position};
static void drop_refs(void *data){
 struct togari *t=data;
 put_device(t->afe.parent);put_device(t->adm.parent);
}
static int probe(struct platform_device *pdev){
 struct device *d=&pdev->dev;
 struct snd_card *card;
 struct togari *t;
 int rc;
 if(!qport||!of_machine_is_compatible("sony,xperia-togari")||!q6core_is_adsp_ready())return -ENODEV;
 t=devm_kzalloc(d,sizeof(*t),GFP_KERNEL);if(!t)return -ENOMEM;
 t->afe.init_name="tgafe";t->adm.init_name="tgadm";t->dev=d;
 t->afe.parent=bus_find_device_by_name(&aprbus,NULL,"aprsvc:service:4:4");
 t->adm.parent=bus_find_device_by_name(&aprbus,NULL,"aprsvc:service:4:8");
 TRY(devm_add_action_or_reset(d,drop_refs,t));
 if(!t->afe.parent||!t->adm.parent||!dev_get_drvdata(t->afe.parent)||!dev_get_drvdata(t->adm.parent))return -ENODEV;
 t->reset=devm_gpiod_get(d,"reset",GPIOD_OUT_HIGH);
 if(IS_ERR(t->reset))return PTR_ERR(t->reset);
 if(!devm_request_mem_region(d,SLIM,SZ,"togari-audio"))return -EBUSY;
 t->base=devm_ioremap(d,SLIM,SZ);
 if(!t->base)return -ENOMEM;
 TRY(dma_coerce_mask_and_coherent(d,DMA_BIT_MASK(32)));
 TRY(snd_devm_card_new(d,-1,"Togari",THIS_MODULE,0,&card));
 strscpy(card->driver,"Togari");strscpy(card->shortname,"Togari");
 strscpy(card->longname,"Sony Xperia Z Ultra - WCD9320");
 TRY(snd_pcm_new(card,"Taiko",0,1,1,&t->pcm));
 strscpy(t->pcm->name,"Togari Speaker and Microphone");
 t->pcm->private_data=t;
 for(int i=0;i<2;i++){INIT_WORK(&t->sides[i].gate,gate_worker);snd_pcm_set_ops(t->pcm,i,&ops);}
 TRY(snd_pcm_set_managed_buffer_all(t->pcm,SNDRV_DMA_TYPE_DEV,d,PERIOD*BLOCKS,PERIOD*BLOCKS));
 platform_set_drvdata(pdev,t);
 rc=snd_card_register(card);return rc;
}
static int sleep_prepare(struct device *dev){
 struct togari *t=dev_get_drvdata(dev);
 snd_pcm_suspend_all(t->pcm);
 for(int i=0;i<2;i++)if(t->sides[i].ss && t->sides[i].powered)teardown(t->sides[i].ss);
 return 0;
}
static DEFINE_SIMPLE_DEV_PM_OPS(tgpm,sleep_prepare,NULL);
static const struct of_device_id ids[]={{.compatible="sony,togari-q6-pcm"},{}};
static struct platform_driver drv={.probe=probe,.driver={.name="togari-sound",.of_match_table=ids,.pm=pm_sleep_ptr(&tgpm)}};
module_platform_driver(drv);
MODULE_DESCRIPTION("Togari 48 kHz Q6 and Taiko audio");
MODULE_LICENSE("GPL");
