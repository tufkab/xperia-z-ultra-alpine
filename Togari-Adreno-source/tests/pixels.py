"""Render and verify GPU pixels off-screen, with no display changes."""
import ctypes as c, os, time, sys
P,I,U,F,S=c.c_void_p,c.c_int,c.c_uint,c.c_float,c.c_char_p
os.environ.update(LIBGL_ALWAYS_SOFTWARE='0',EGL_LOG_LEVEL='warning')
gl=c.CDLL('libGLESv2.so.2')
egl=c.CDLL('libEGL.so.1')
gbm=c.CDLL('libgbm.so.1')
def fn(lib,name,ret,*args):
 f=getattr(lib,name); f.argtypes=args; f.restype=ret
 return f
def ints(*a):return (I*len(a))(*a)
def ok(x,what):
 if not x:raise RuntimeError(what+' egl=%#x gl=%#x'%(egl.eglGetError(),gl.glGetError()))
 return x
fd=os.open('/dev/dri/renderD128',os.O_RDWR|os.O_CLOEXEC)
dev=ok(fn(gbm,'gbm_create_device',P,I)(fd),'gbm')
d=ok(fn(egl,'eglGetPlatformDisplay',P,U,P,P)(0x31D7,dev,None),'display')
ok(fn(egl,'eglInitialize',U,P,P,P)(d,None,None),'init')
config=P();n=I()
a=ints(0x3033,0,0x3040,4,0x3038)
ok(fn(egl,'eglChooseConfig',U,P,P,P,I,P)(d,a,c.byref(config),1,c.byref(n)) and n.value,'config')
ctx=ok(fn(egl,'eglCreateContext',P,P,P,P,P)(d,config,None,ints(0x3098,2,0x3038)),'ctx')
current=fn(egl,'eglMakeCurrent',U,P,P,P,P)
ok(current(d,None,None,ctx),'make current')
get=fn(gl,'glGetString',S,U)
renderer=get(0x1f01).decode()
print('GL:',get(0x1f00).decode(),renderer,get(0x1f02).decode(),flush=True)
if not any(x in renderer.lower() for x in ('fd330','adreno (tm) 330','adreno 330')):sys.exit('No confirmed Adreno 330 renderer')
def shader(t,s):
 k=gl.glCreateShader(t)
 fn(gl,'glShaderSource',None,U,I,P,P)(k,1,c.byref(S(s)),None)
 gl.glCompileShader(k)
 v=I()
 gl.glGetShaderiv(k,0x8B81,c.byref(v))
 ok(v.value,'compile')
 return k
p=gl.glCreateProgram()
gl.glAttachShader(p,shader(0x8b31,b'attribute vec2 xy;void main(){gl_Position=vec4(xy,0.,1.);}'))
gl.glAttachShader(p,shader(0x8b30,b'precision mediump float;uniform float shade;void main(){gl_FragColor=vec4(step(128.,gl_FragCoord.x),step(128.,gl_FragCoord.y),shade,1.);}'))
gl.glBindAttribLocation(p,0,b'xy');gl.glLinkProgram(p);linked=I()
gl.glGetProgramiv(p,0x8b82,c.byref(linked));ok(linked.value,'link')
gl.glUseProgram(p);u=gl.glGetUniformLocation(p,b'shade')
tex=U();fb=U()
gl.glGenTextures(1,c.byref(tex));gl.glBindTexture(0x0de1,tex)
gl.glTexParameteri(0x0de1,0x2801,0x2600)
gl.glTexImage2D(0x0de1,0,0x1908,256,256,0,0x1908,0x1401,None)
gl.glGenFramebuffers(1,c.byref(fb));gl.glBindFramebuffer(0x8d40,fb)
gl.glFramebufferTexture2D(0x8d40,0x8ce0,0x0de1,tex,0)
ok(gl.glCheckFramebufferStatus(0x8d40)==0x8cd5,'framebuffer')
gl.glViewport(0,0,256,256)
verts=(F*6)(-1,-1,3,-1,-1,3)
gl.glEnableVertexAttribArray(0);gl.glVertexAttribPointer(0,2,0x1406,0,0,verts)
px=(c.c_ubyte*4)()
t=time.monotonic()
frames=int(sys.argv[1]) if len(sys.argv)>1 else 8
for j in range(frames):
 gl.glUniform1f(u,F(j%2));gl.glDrawArrays(4,0,3)
 for x,y in [(32,32),(32,192),(192,32),(192,192)]:
  gl.glReadPixels(x,y,1,1,0x1908,0x1401,px)
  want=(255*(x>128),255*(y>128),255*(j%2),255)
  ok(tuple(px)==want,'pixel %d,%d %s != %s'%(x,y,tuple(px),want))
 ok(gl.glGetError()==0,'draw')
print('PASS',frames,'shader draws,',frames*4,'pixel checks in %.3f s'%(time.monotonic()-t),flush=True)
current(d,None,None,None);fn(egl,'eglDestroyContext',U,P,P)(d,ctx)
fn(egl,'eglTerminate',U,P)(d);fn(gbm,'gbm_device_destroy',None,P)(dev);os.close(fd)
