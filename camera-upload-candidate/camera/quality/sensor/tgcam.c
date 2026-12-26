// SPDX-License-Identifier: GPL-2.0-only
/* Experimental Togari IMX132/134 driver. Keep sensors in
 * reset until STREAMON. Recheck the silicon ID before register writes. */
#include <linux/clk.h>
#include <linux/delay.h>
#include <linux/gpio/consumer.h>
#include <linux/i2c.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/regulator/consumer.h>
#include <media/v4l2-async.h>
#include <media/v4l2-ctrls.h>
#include <media/v4l2-device.h>
#include <media/v4l2-subdev.h>
struct tg_reg { u16 addr; u8 val; };
#include "modes.h"
struct tg {
 struct v4l2_subdev sd;
 struct v4l2_ctrl_handler controls;
 struct media_pad pad;
 struct i2c_client *client;
 struct gpio_desc *reset;
 struct regulator *rails[4];
 struct clk *clk;
 struct mutex lock;
 bool rear, running, clocked, full;
 struct v4l2_ctrl *exp, *gain;
 int enabled;
 s64 freq;
};
static bool preview;
module_param(preview, bool, 0600);
static int wr(struct tg *s, u16 reg, u8 value)
{
 u8 msg[] = {reg >> 8, reg, value};
 int ret = i2c_master_send(s->client, msg, sizeof(msg));
 if (ret == sizeof(msg)) return 0;
 dev_err(&s->client->dev, "tgcam write %04x failed %d\n", reg, ret);
 return ret < 0 ? ret : -EIO;
}
static int read16(struct tg *s, u16 reg)
{
 u8 a[]={reg >> 8, reg}, data[2];
 struct i2c_msg m[]={
  {.addr=s->client->addr,.len=2,.buf=a},
  {.addr=s->client->addr,.flags=I2C_M_RD,.len=2,.buf=data},
 };
 int rc=i2c_transfer(s->client->adapter,m,2);
 return rc==2 ? data[0]*256+data[1] : rc<0 ? rc : -EIO;
}
static void off(struct tg *s)
{
 gpiod_set_value_cansleep(s->reset,1);
 usleep_range(1000,1500);
 if(s->clocked) clk_disable_unprepare(s->clk);
 s->clocked=false;
 while(s->enabled) {
  regulator_disable(s->rails[--s->enabled]);
  usleep_range(1000,1500);
 }
 s->running=false;
}
static int power(struct tg *s)
{
 int i,ret;
 if(clk_get_rate(s->clk)!=19200000) return -EINVAL;
 for(i=0;i<(s->rear?4:3);++i) {
  ret=regulator_enable(s->rails[i]);
  if(ret) return ret;
  ++s->enabled;
  usleep_range(2000,2500);
 }
 gpiod_set_value_cansleep(s->reset,0);
 usleep_range(1500,2000);
 ret=clk_prepare_enable(s->clk);
 if(ret) return ret;
 s->clocked=true;
 msleep(15);
 ret=read16(s,s->rear?0x16:0);
 if(ret<0) return ret;
 dev_info(&s->client->dev,"tgcam ID %04x\n",ret);
 return (ret&0xfff)==(s->rear?0x134:0x132)?0:-ENODEV;
}
static int exposure(struct tg *s, u16 lines, u8 gain)
{
 int rc=wr(s,0x104,1), end;
 if(!rc) rc=wr(s,0x202,lines>>8);
 if(!rc) rc=wr(s,0x203,lines);
 if(!rc) rc=wr(s,0x205,gain);
 end=wr(s,0x104,0);
 if(rc || end) return rc ? rc : end;
 return 0;
}
static int set_control(struct v4l2_ctrl *ctrl)
{
 struct tg *s=container_of(ctrl->handler,struct tg,controls);
 if(!s->running) return 0;
 return exposure(s,s->exp->val,s->gain->val);
}
static const struct v4l2_ctrl_ops ctrl_ops={.s_ctrl=set_control};
static int start(struct tg *s)
{
 const struct tg_reg *t=s->full?full_table:s->rear?rear_table:front_table;
 int i,n=s->full?ARRAY_SIZE(full_table):s->rear?ARRAY_SIZE(rear_table):ARRAY_SIZE(front_table);
 bool live=READ_ONCE(preview);
 int rc=power(s);
 if(rc) return rc;
 rc=wr(s,0x103,1);
 if(rc) return rc;
 msleep(10);
 rc=wr(s,0x100,0);
 if(rc) return rc;
 rc=wr(s,0x104,1);
 if(rc) return rc;
 for(i=0;i<n;i++) {
  rc=wr(s,t[i].addr,t[i].val);
  if(rc) return rc;
 }
 if((rc=wr(s,0x600,0)) || (rc=wr(s,0x601,live?0:2)) || (rc=wr(s,0x104,0))) return rc;
 rc=exposure(s,s->exp->val,s->gain->val);
 if(rc) return rc;
 msleep(2);
 if(read16(s,0x34c)!=(s->full?3280:s->rear?1640:1976) ||
    read16(s,0x34e)!=(s->full?2464:s->rear?1232:1200) || read16(s,0x600)!=(live?0:2)) return -EIO;
 dev_info(&s->client->dev,"tgcam %s start\n",live?"preview":"bars");
 return wr(s,0x100,1);
}
static int stream(struct v4l2_subdev *sd,int on)
{
 struct tg *s=container_of(sd,struct tg,sd);
 int rc=0;
 mutex_lock(&s->lock);
 if(!!on!=s->running) {
  if(on) {
   rc=start(s);
   if(rc) off(s);
   else s->running=true;
  } else {
   rc=wr(s,0x100,0);
   msleep(45);
   off(s);
  }
 }
 mutex_unlock(&s->lock);
 return rc;
}
static int fmt(struct v4l2_subdev *sd,struct v4l2_subdev_state *st,struct v4l2_subdev_format *f)
{
 struct tg *s=container_of(sd,struct tg,sd);
 if(f->pad || f->stream) return -EINVAL;
 f->format=(struct v4l2_mbus_framefmt){.width=s->full?3280:s->rear?1640:1976,.height=s->full?2464:s->rear?1232:1200,
  .code=MEDIA_BUS_FMT_SBGGR10_1X10,.field=V4L2_FIELD_NONE,.colorspace=V4L2_COLORSPACE_RAW};
 return 0;
}
static int set_fmt(struct v4l2_subdev *sd,struct v4l2_subdev_state *st,struct v4l2_subdev_format *f)
{
 struct tg *s=container_of(sd,struct tg,sd);
 bool full=s->rear && f->format.width>=3280;
 int rc;
 if(f->pad || f->stream) return -EINVAL;
 mutex_lock(&s->lock);
 if(f->which==V4L2_SUBDEV_FORMAT_ACTIVE) {
  if(s->running){mutex_unlock(&s->lock);return -EBUSY;}
  s->full=full;
 }
 rc=fmt(sd,st,f);
 if(s->rear){f->format.width=full?3280:1640;f->format.height=full?2464:1232;}
 mutex_unlock(&s->lock);
 return rc;
}
static int code(struct v4l2_subdev *sd,struct v4l2_subdev_state *st,struct v4l2_subdev_mbus_code_enum *c)
{
 if(c->pad || c->index || c->stream) return -EINVAL;
 c->code=MEDIA_BUS_FMT_SBGGR10_1X10;
 return 0;
}
static const struct v4l2_subdev_pad_ops pads={.enum_mbus_code=code,.get_fmt=fmt,.set_fmt=set_fmt};
static const struct v4l2_subdev_video_ops video={.s_stream=stream};
static const struct v4l2_subdev_ops ops={.video=&video,.pad=&pads};
static int probe(struct i2c_client *c)
{
 struct device *dev=&c->dev;
 const char *names[]={"vdig","vio","vana","vaf"};
 const int uv[]={1200000,0,2700000,2600000};
 struct tg *s=devm_kzalloc(dev,sizeof(*s),GFP_KERNEL);
 struct v4l2_ctrl *ctrl;
 int rc,i,pixels;
 if(!s) return -ENOMEM;
 s->rear=of_device_is_compatible(dev->of_node,"sony,togari-imx134");
 if(c->addr!=(s->rear?16:54)) return -ENODEV;
 s->client=c;
 mutex_init(&s->lock);
 s->clk=devm_clk_get(dev,NULL);
 if(IS_ERR(s->clk)) return PTR_ERR(s->clk);
 s->reset=devm_gpiod_get(dev,"reset",GPIOD_OUT_HIGH);
 if(IS_ERR(s->reset)) return PTR_ERR(s->reset);
 for(i=0;i<(s->rear?4:3);i++){
  s->rails[i]=devm_regulator_get(dev,names[i]);
  if(IS_ERR(s->rails[i])) return PTR_ERR(s->rails[i]);
  if(uv[i]){
   rc=regulator_set_voltage(s->rails[i],uv[i],uv[i]);
   if(rc) return rc;
  }
 }
 rc=clk_set_rate(s->clk,19200000);
 if(rc) return rc;
 rc=power(s);
 off(s);
 if(rc) return rc;
 v4l2_i2c_subdev_init(&s->sd,c,&ops);
 snprintf(s->sd.name,sizeof(s->sd.name),"togari-imx%s",s->rear?"134":"132");
 s->sd.flags|=V4L2_SUBDEV_FL_HAS_DEVNODE;
 s->sd.entity.function=MEDIA_ENT_F_CAM_SENSOR;
 s->pad.flags=MEDIA_PAD_FL_SOURCE;
 s->freq=s->rear?340000000:196800000;
 pixels=s->rear?272000000:78720000;
 v4l2_ctrl_handler_init(&s->controls,4);
 s->controls.lock=&s->lock;
 s->exp=v4l2_ctrl_new_std(&s->controls,&ctrl_ops,V4L2_CID_EXPOSURE,4,s->rear?2500:1210,1,s->rear?600:300);
 s->gain=v4l2_ctrl_new_std(&s->controls,&ctrl_ops,V4L2_CID_ANALOGUE_GAIN,0,192,1,0);
 ctrl=v4l2_ctrl_new_int_menu(&s->controls,NULL,V4L2_CID_LINK_FREQ,0,0,&s->freq);
 if(ctrl) ctrl->flags|=V4L2_CTRL_FLAG_READ_ONLY;
 v4l2_ctrl_new_std(&s->controls,NULL,V4L2_CID_PIXEL_RATE,pixels,pixels,1,pixels);
 s->sd.ctrl_handler=&s->controls;
 rc=s->controls.error;
 if(rc) goto free;
 rc=media_entity_pads_init(&s->sd.entity,1,&s->pad);
 if(rc) goto free;
 rc=v4l2_async_register_subdev(&s->sd);
 if(!rc) return 0;
 media_entity_cleanup(&s->sd.entity);
free:
 v4l2_ctrl_handler_free(&s->controls);
 return rc;
}
static void detach(struct i2c_client *c)
{
 struct v4l2_subdev *sd=i2c_get_clientdata(c);
 v4l2_async_unregister_subdev(sd);
 stream(sd,0);
 media_entity_cleanup(&sd->entity);
 v4l2_ctrl_handler_free(sd->ctrl_handler);
}
static const struct of_device_id ids[]={{.compatible="sony,togari-imx132"},{.compatible="sony,togari-imx134"},{}};
MODULE_DEVICE_TABLE(of,ids);
static struct i2c_driver drv={.driver={.name="tgcam",.of_match_table=ids},.probe=probe,.remove=detach};
module_i2c_driver(drv);
MODULE_LICENSE("GPL");
