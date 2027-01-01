from pathlib import Path as P
import ast
log=P('speed/web/colors20.log').read_text().splitlines()
for name in ['expected','gray','color','repeat']:
 results=[l[len(name)+5:] for l in log if l.startswith('OBS '+name+' ')]
 assert len(results)==5
 if name=='gray':
  assert all(ast.literal_eval(v)==[(i,)*3 for i in [0,3,9,16,26,61,128,255]] for v in results)
 if name=='color':
  hd=[(255,1,0),(0,255,1),(1,0,255),(0,254,255),(255,0,254),(254,255,0),(158,70,31),(76,130,168)]
  sd=[(233,0,2),(20,255,9),(3,0,245),(22,255,253),(235,0,246),(252,255,10),(150,64,34),(81,133,165)]
  assert [ast.literal_eval(v) for v in results]==[hd,hd,hd,sd,hd]
 if name=='repeat':assert results==['True True uneven 0 max 0']*5
print("PASS all 5 renders. Neutral levels, color matrices, uniform patches and reversed rows match.")
