/* Sony C6806 PM8941 DIV_CLK1 and GPIO15, all values restored at exit */
static const u16 regs[]={0x5b43,0xce41,0xce42,0xce45,0xce40};
static const u8 settings[]={2,2,5,1,0x14};
static u32 orig[5];
static struct regmap *pm;
static struct device *gpio;
static void restore(void){
 int i;
 for(i=4;i>=0;i--)regmap_write(pm,regs[i],orig[i]);
 put_device(gpio);
}
static int clockon(void){
 struct of_phandle_args spec={.args_count=1,.args={46}};
 int ret=-ENODEV,i;
 unsigned int enabled;
 gpio=bus_find_device_by_name(&platform_bus_type,NULL,"fc4cf000.spmi:pm8941@0:gpio@c000");
 if(!gpio)return -ENODEV;
 pm=dev_get_regmap(gpio->parent,NULL);
 if(!pm || regmap_read(pm,0x5b46,&enabled))goto fail;
 for(i=0;i<5;i++)if(regmap_read(pm,regs[i],&orig[i]))goto fail;
 pr_debug("tgpath: before div=%x enable=%x gpio=%x\n",orig[0],enabled,orig[4]);
 if(orig[4]!=0)return put_device(gpio),-EBUSY;
 spec.np=of_find_compatible_node(NULL,NULL,"qcom,rpmcc-msm8974");
 if(!spec.np)goto fail;
 mclk=of_clk_get_from_provider(&spec);
 of_node_put(spec.np);
 if(IS_ERR(mclk)){ret=PTR_ERR(mclk);goto fail;}
 /* A warm boot may leave the firmware vote active. Reconcile it via
  * RPM with the pin disconnected. Never set a divider on a live clock. */
 if(enabled&0x80){
  ret=-EBUSY;
  if(orig[0]!=0)goto release;
  ret=clk_prepare_enable(mclk);
  if(ret)goto release;
  clk_disable_unprepare(mclk);
  for(i=0;i<20;i++){
   usleep_range(1000,1500);
   ret=regmap_read(pm,0x5b46,&enabled);
   if(ret)goto release;
   if(!(enabled&0x80))break;
  }
  if(enabled&0x80){ret=-EBUSY;goto release;}
  pr_info_once("Togari: reconciled firmware clock vote via RPM\n");
 }
 for(i=0;i<5;i++){
  ret=regmap_write(pm,regs[i],settings[i]);
  if(ret)goto revert;
 }
 ret=clk_prepare_enable(mclk);
 if(ret)goto revert;
 usleep_range(1100,1500);

 return 0;
revert:
 clk_put(mclk);restore();return ret;
release:
 clk_put(mclk);
fail:
 put_device(gpio);return ret;
}
