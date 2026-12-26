#include <linux/clk.h>
#include <linux/clk-provider.h>
#include <linux/regmap.h>
static struct clk *mclk;
#include "clock.h"
#include "mic.h"
static int analog(void)
{
 TRY(wr(pgd,0,2));TRY(wr(pgd,0x314,3));
 TRY(wr(pgd,0x104,4));
 TRY(upd(0x101,0x80,0x80));TRY(upd(0x101,4,4));TRY(upd(0x101,1,1));usleep_range(1100,1300);TRY(upd(0x101,0x80,0));
 TRY(upd(0x108,0x0c,4));TRY(upd(0x108,1,1));usleep_range(1100,1300);
 TRY(upd(0x109,2,0));TRY(upd(0x109,4,4));TRY(upd(0x311,1,1));usleep_range(80,120);
 pr_debug("tgpath: chip=%x clk=%x buffer=%x/%x bias=%x\n",read8(pgd,1),read8(pgd,0x311),read8(pgd,0x108),read8(pgd,0x109),read8(pgd,0x101));
 return 0;
}
static int spk_setup(void)
{
 TRY(wr(pgd,0x1e2,0x97));TRY(wr(pgd,0x1e3,1));TRY(wr(pgd,0x1e4,0));
 TRY(wr(pgd,0x365,0));TRY(upd(0x1e0,0x7c,0x14));
 TRY(wr(pgd,0x2e3,8));TRY(wr(pgd,0x2e4,0x78));TRY(wr(pgd,0x2e5,0x80));
 TRY(wr(pgd,0x38e,0x65));TRY(upd(0x1a2,0x80,0x80));
 TRY(upd(0x301,0x40,0x40));TRY(upd(0x301,0x40,0));TRY(upd(0x30f,0x40,0x40));
 TRY(wr(pgd,0x2e7,0xf0));
 pr_debug("tgpath: mix=%x gain=%x dac=%x spk=%x fs=%x\n",read8(pgd,0x38e),read8(pgd,0x2e7),read8(pgd,0x1e0),read8(pgd,0x1df),read8(pgd,0x2e4));
 return 0;
}
static void mute(void){
 {upd(0x1df,0x80,0);msleep(5);upd(0x30f,0x40,0);upd(0x1a2,0x80,0);}
 upd(0x311,1,0);upd(0x109,4,0);upd(0x108,1,0);upd(0x101,5,0);
}
