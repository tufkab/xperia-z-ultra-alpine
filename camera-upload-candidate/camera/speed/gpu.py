"""Desktop OpenGL 3.1. All image processing and display stay on the handset."""
import ctypes as c
import time
G=c.CDLL('libGL.so.1')
I,U,F,B,P,S=c.c_int,c.c_uint,c.c_float,c.c_ubyte,c.c_void_p,c.c_char_p
def api(n,r,*args):
 f=getattr(G,'gl'+n);f.argtypes=args;f.restype=r
 return f
for line in '''GetString S U
GetError U
GetIntegerv v UP
CreateProgram U
CreateShader U U
ShaderSource v UIPP
CompileShader v U
GetShaderiv v UUP
GetShaderInfoLog v UIPP
AttachShader v UU
DeleteShader v U
LinkProgram v U
GetProgramiv v UUP
GetProgramInfoLog v UIPP
UseProgram v U
GenVertexArrays v IP
BindVertexArray v U
GenTextures v IP
ActiveTexture v U
BindTexture v UU
TexParameteri v UUI
TexImage2D v UIIIIIUUP
TexSubImage2D v UIIIIIUUP
GenFramebuffers v IP
BindFramebuffer v UU
FramebufferTexture2D v UUUUI
CheckFramebufferStatus U U
GetUniformLocation I US
Uniform1i v II
Uniform1f v IF
Uniform2f v IFF
Uniform2i v III
Disable v U
ClearColor v FFFF
Clear v U
Viewport v IIII
DrawArrays v UII
Finish v
ReadPixels v IIIIUUP'''.splitlines():
 n,r,*a=line.split()
 globals()[n]=api(n,globals().get(r),*[globals()[k] for k in ''.join(a)])
VERT="""#version 140
out vec2 uv;
void main(){
 uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);
 gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
RAW="""#version 140
uniform usampler2D sensor;
uniform sampler2D curve;
uniform ivec2 dims;
uniform int row0;
uniform int bin4;
uniform ivec2 origin;
out vec4 outColor;
uint atByte(int x,int y){return texelFetch(sensor,ivec2(x,y-row0),0).r;}
vec2 pairAt(int x,int y){
 int pos=5*(x>>2);
 int shift=x&2;
 uint lo=atByte(pos+4,y)>>uint(shift*2);
 return 4.*vec2(atByte(pos+shift,y),atByte(pos+shift+1,y))+vec2(lo&3u,(lo>>2u)&3u);
}
void main(){
 ivec2 p=ivec2(gl_FragCoord.xy)*(bin4==1?4:2)+origin;
 int x=p.x,y=p.y,l=max(0,x-2),r=min(dims.x-2,x+2),u=max(y-1,1),d=min(y+2,dims.y-2);
 ivec3 rgb;
 if(bin4==1){
  vec2 bg=pairAt(x,y)+pairAt(x+2,y)+pairAt(x,y+2)+pairAt(x+2,y+2);
  vec2 gr=pairAt(x,y+1)+pairAt(x+2,y+1)+pairAt(x,y+3)+pairAt(x+2,y+3);
  rgb=ivec3(floor(vec3(gr.y,(gr.x+bg.y)*.5,bg.x)*.25+.5));
 }else{
  vec2 bg=pairAt(x,y),gr=pairAt(x,y+1);
  vec2 bgd=pairAt(x,d),gru=pairAt(x,u);
  vec2 b=9.*bg+3.*bgd+3.*vec2(pairAt(r,y).x,pairAt(l,y).y)+vec2(pairAt(r,d).x,pairAt(l,d).y);
  vec2 a=9.*gr+3.*gru+3.*vec2(pairAt(r,y+1).x,pairAt(l,y+1).y)+vec2(pairAt(r,u).x,pairAt(l,u).y);
  vec4 cells=floor((vec4(a,b)+8.)/16.);
  rgb=ivec3(cells.y,floor((cells.x+cells.w+1.)*.5),cells.z);
 }
 outColor=vec4(texelFetch(curve,ivec2(rgb.r,0),0).r,texelFetch(curve,ivec2(rgb.g,1),0).r,texelFetch(curve,ivec2(rgb.b,2),0).r,1.);
}"""
SHOW="""#version 140
in vec2 uv;
uniform sampler2D rgb;
uniform vec2 stepSize;
uniform int rot;
uniform float crop;
uniform float sharp;
out vec4 outColor;
void main(){
 vec2 p=(uv-.5)*vec2(crop,-crop);
 if(rot==1)p=vec2(p.y,-p.x);
 if(rot==2)p=-p;
 if(rot==3)p=vec2(-p.y,p.x);
 p+=.5;
 vec2 dx=vec2(stepSize.x,0.),dy=vec2(0.,stepSize.y);
 vec3 v=texture(rgb,p).rgb;
 vec3 delta=4.*v-texture(rgb,p-dx).rgb-texture(rgb,p+dx).rgb-texture(rgb,p-dy).rgb-texture(rgb,p+dy).rgb;
 float edge=abs(delta.g)>.035?clamp(delta.g*sharp,-.055,.055):0.;
 float y=dot(v,vec3(.25,.5,.25));
 vec3 smoothChroma=clamp((delta.ggg-delta)*.125,vec3(-.047),vec3(.047));
 outColor=vec4(v+smoothChroma+(v-y)*.1875+edge,1.);
}"""
T=0x0de1; FB=0x8d40; A=0x8ce0; R=0x1903; RI=0x8d94; RGBA=0x1908; BYTE=0x1401
def check(where):
 e=GetError()
 if e:raise RuntimeError((where,hex(e)))
def program(fs):
 prog=CreateProgram()
 for kind,code in ((0x8b31,VERT),(0x8b30,fs)):
  shader=CreateShader(kind)
  src=S(code.encode())
  ShaderSource(shader,1,c.byref(src),None);CompileShader(shader)
  ok=I();GetShaderiv(shader,0x8b81,c.byref(ok))
  if not ok.value:
   buf=c.create_string_buffer(2048);GetShaderInfoLog(shader,len(buf),None,buf)
   raise RuntimeError(buf.value)
  AttachShader(prog,shader);DeleteShader(shader)
 LinkProgram(prog);GetProgramiv(prog,0x8b82,c.byref(ok))
 if not ok.value:
  buf=c.create_string_buffer(2048);GetProgramInfoLog(prog,len(buf),None,buf)
  raise RuntimeError(buf.value)
 return prog
def loc(p,name):return GetUniformLocation(p,name.encode())
def fmtTex(tex,unit,smooth=False):
 ActiveTexture(0x84c0+unit);BindTexture(T,tex)
 for a in (0x2800,0x2801):TexParameteri(T,a,0x2601 if smooth else 0x2600)
 for a in (0x2802,0x2803):TexParameteri(T,a,0x812f)
def current(enum):
 i=I();GetIntegerv(enum,c.byref(i));return i.value
class GPU:
 def __init__(self):
  print('GPU',GetString(0x1f01),GetString(0x1f02),flush=True)
  if b'FD330' not in GetString(0x1f01):raise RuntimeError('hardware GL unavailable')
  self.first=program(RAW);self.show=program(SHOW)
  self.vao=U();GenVertexArrays(1,c.byref(self.vao));BindVertexArray(self.vao)
  self.fbo=U();GenFramebuffers(1,c.byref(self.fbo))
  ts=(U*3)();GenTextures(3,ts)
  self.raw,self.lut,self.rgb=ts
  fmtTex(self.raw,0);fmtTex(self.lut,1)
  TexImage2D(T,0,0x8229,1024,3,0,R,BYTE,None)
  fmtTex(self.rgb,2,True)
  self.last=None; self.dims=None;self.active=False
  UseProgram(self.first)
  Uniform1i(loc(self.first,'sensor'),0);Uniform1i(loc(self.first,'curve'),1)
  UseProgram(self.show);Uniform1i(loc(self.show,'rgb'),2)
  self.ul={s:loc(self.show,s) for s in ('stepSize','rot','crop','sharp')}
  check('init')
 def begin(self):
  for e in (0x0be2,0x0c11,0x0b71,0x0b44,0x8db9):Disable(e)
  BindVertexArray(self.vao)
 def upload(self,buf,w,h,pitch,curve,zoom=False):
  self.begin()
  prev=current(0x8ca6)
  changed=(w,h,pitch)!=self.dims
  self.dims=w,h,pitch
  large=w>2400
  self.large=large
  W=w//4 if large else w//2
  H=h//4 if large else h//2
  self.small=W,H
  BindFramebuffer(FB,self.fbo)
  if changed:
   Finish()
   fmtTex(self.rgb,2,True)
   TexImage2D(T,0,0x8058,W,H,0,RGBA,BYTE,None)
   FramebufferTexture2D(FB,A,T,self.rgb,0)
   if CheckFramebufferStatus(FB)!=0x8cd5:raise RuntimeError('Incomplete target')
  ActiveTexture(0x84c1);BindTexture(T,self.lut)
  if curve!=self.last:
   TexSubImage2D(T,0,0,0,1024,3,R,BYTE,curve)
   self.last=curve
  ActiveTexture(0x84c0);BindTexture(T,self.raw)
  height=620 if large else h
  if changed:TexImage2D(T,0,0x8232,pitch,height,0,RI,BYTE,None)
  check('alloc')
  UseProgram(self.first)
  Uniform2i(loc(self.first,'dims'),w,h)
  Uniform1i(loc(self.first,'bin4'),int(large and not zoom))
  div=4 if large and not zoom else 2
  bands=(4 if not zoom else 2) if large else 1
  left,top=(w//4,h//4) if large and zoom else (0,0)
  Uniform2i(loc(self.first,'origin'),left,top)
  for i in range(bands):
   ya=i*H//bands
   yb=(i+1)*H//bands
   j=max(0,top+ya*div-2)
   end=min(h,top+yb*div+2)
   Uniform1i(loc(self.first,'row0'),j)
   TexSubImage2D(T,0,0,0,pitch,end-j,RI,BYTE,c.byref(buf,j*pitch))
   Viewport(0,ya,W,yb-ya)
   DrawArrays(4,0,3)
   if large:Finish()
  BindFramebuffer(FB,prev)
  self.active=True
  check('RAW10')
 def paint(self,width,height,rot,zoom,low):
  self.begin();ClearColor(.043,.082,.125,1);Clear(0x4000)
  if not self.active:return
  w,h,_=self.dims
  x,y=(h,w) if rot%2 else (w,h)
  scale=min(width/x,height/y);x=int(x*scale);y=int(y*scale)
  Viewport((width-x)//2,(height-y)//2,x,y)
  UseProgram(self.show);ActiveTexture(0x84c2);BindTexture(T,self.rgb)
  Uniform2f(self.ul['stepSize'],1/self.small[0],1/self.small[1]);Uniform1i(self.ul['rot'],rot)
  Uniform1f(self.ul['crop'],.5 if zoom and not self.large else 1.)
  Uniform1f(self.ul['sharp'],.0625 if low else .15625)
  DrawArrays(4,0,3);ActiveTexture(0x84c0);check('display')
