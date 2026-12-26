import bpy,math,os,json,random
from math import sin,cos,pi,sqrt,exp,atan2
from mathutils import Vector,Matrix
import numpy as np
from collections import defaultdict
os.chdir(os.path.dirname(os.path.abspath(__file__)))
random.seed(42)
rr=random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.resolution_x=1600;sc.render.resolution_y=900;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new("冬夜");sc.world.color=(.045,.085,.17)
sc.view_settings.view_transform='AgX'
def group(name):
 global co
 co=bpy.data.collections.new(name);sc.collection.children.link(co)
def obj(name,data):
 o=bpy.data.objects.new(name,data);co.objects.link(o);return o
def color(hex):
 return tuple(((int(hex[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
mats={}
def mat(c):
 if c not in mats:
  m=bpy.data.materials.new(c);m.use_nodes=True;v=color(c);m.diffuse_color=v;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=v
  b.inputs['Roughness'].default_value=.23 if c in [sea,glass] else .78
  if c in ['86bbba','91bbc6']:
   b.inputs['Alpha'].default_value=.26;m.surface_render_method='BLENDED';b.inputs['Roughness'].default_value=.14
  if c in [light,gold]:
   b.inputs['Emission Color'].default_value=v;b.inputs['Emission Strength'].default_value=2 if c==light else .52
  mats[c]=m
 return mats[c]
snow='e5edf6';ice='bbd1e2';rock='506583';sea='1e526d';green='22504d';pine='153941';wood='784835';dark='392e34';road='a0b6cd';red='a63e36';gold='e9ad56';light='ffb958';glass='5a9da8';white='f5e1c2';slate='334360'
geo=defaultdict(lambda:[[],[]])
def mesh(c,V,F):
 vs,fs=geo[c];n=len(vs);vs.extend(V);fs.extend(tuple(n+j for j in f) for f in F)
def flush(name):
 for c,(v,f) in geo.items():
  if not f:continue
  me=bpy.data.meshes.new(name+c);me.from_pydata(v,[],f);me.materials.append(mat(c));me.update();ob=obj(name+' · '+c,me)
  if c in ['e8eff8','646f7c'] or ('星树' in name and c!=wood):
   for p in me.polygons:p.use_smooth=True
 geo.clear()
def pillow(x,y,z,a,b,h,c,rot,tilt):
 T=Matrix.Rotation(rot,3,'Z')@Matrix.Rotation(tilt,3,'X')
 def world(X,Y,Z):return tuple(T@Vector((X,Y,Z))+Vector((x,y,z)))
 V=[];F=[]
 N=max(5,int(a*2.8));M=max(5,int(b*2.8))
 for j in range(M+1):
  for i in range(N+1):
   u=i/N-.5;v=j/M-.5
   V.append(world(u*a,v*b,h*.5+.103*(1-4*u*u)*(1-4*v*v)+.018*sin(i*1.83+x)*cos(j*1.64+y)))
   if i*j:
    k=len(V)-1;F.append((k-N-2,k-N-1,k,k-1))
 ids=list(range(N))+[j*(N+1)+N for j in range(M)]+[M*(N+1)+i for i in range(N,0,-1)]+[j*(N+1) for j in range(M,0,-1)]
 for j in range(2):
  nxt=[]
  for k,l in enumerate(ids):
   i=l%(N+1) if j==0 else 0
   edge=border[k] if j else l
   u=edge%(N+1)/N-.5;v=(edge//(N+1))/M-.5
   extra=.06+.022*sin(k*2.64+x)
   nxt.append(len(V));V.append(world(u*(a+extra),v*(b+extra),-.5*h-.027*sin(2*k) if j else h*.13))
  for k in range(len(ids)):F.append((ids[k-1],nxt[k-1],nxt[k],ids[k]))
  if j==0:border=ids
  ids=nxt
 F.append(tuple(reversed(ids)));mesh('e8eff8',V,F)
def box(x,y,z,a,b,h,c,rot=0,tilt=0):
 # Slight relief separates timber, plaster, mouldings and glazing at shared planes.
 edge={dark:.006,wood:.0035,light:.009,rock:-.003,ice:.002,slate:-.0015,snow:.005,white:.004,gold:.007,red:.0021,glass:.003,'b23d46':.001,'86bbba':0,'91bbc6':0}.get(c,((int(c,16)%97)/97-.5)*.003)
 a+=edge*2;b+=edge*2;h+=edge*2
 if c==snow and a>1.15 and b>.78 and .1<=h<=.42:return pillow(x,y,z,a,b,h,c,rot,tilt)
 R=Matrix.Rotation(rot,3,'Z')@Matrix.Rotation(tilt,3,'X')
 mesh(c,[tuple(R@Vector((u*a/2,v*b/2,w*h/2))+Vector((x,y,z))) for w in [-1,1] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def tube(p,q,r,c,r2=None,n=8):
 p=Vector(p);q=Vector(q);d=(q-p).normalized()
 if d.length<.01:return
 a=d.orthogonal().normalized();b=d.cross(a);r2=r if r2==None else max(.002,r2)
 mesh(c,[tuple(o+rad*(a*cos(i*2*pi/n)+b*sin(i*2*pi/n))) for o,rad in [(p,r),(q,r2)] for i in range(n)],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
def cyl(x,y,z,r,h,c,top=None,n=12):tube((x,y,z),(x,y,z+h),r,c,top,n)
def line(P,r,c,n=6):
 for a,b in zip(P,P[1:]):tube(a,b,r,c,n=n)
def loop(x,y,z,r,c,w=.05,steps=48):
 line([(x+r*cos(i*2*pi/steps),y+r*sin(i*2*pi/steps),z) for i in range(steps+1)],w,c)
def plane(V,N,c):
 mesh(c,V,[(j,j+1,j+N+1,j+N) for j in range(len(V)-N) if j%N!=N-1])
def spline(P,N=20):
 P=np.array([P[0]]+P+[P[-1]],float); L=[]
 for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
  for t in np.arange(N)/N:L.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return np.array(L+[P[-1]])
from mathutils import Euler,Quaternion
from contextlib import contextmanager
tracks={};crowdPts=[];seats=[];pinePts=[];housings=[]
sc.render.fps=24;sc.frame_end=1440
def orb(x,y,z,rx,ry,rz,c,n=9,m=5):
 V=[]
 for i in range(m+1):
  t=(i+.005)/(m+.01)*pi
  for j in range(n):
   a=j*2*pi/n;V.append((x+rx*cos(a)*sin(t),y+ry*sin(a)*sin(t),z-rz*cos(t)))
 mesh(c,V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m) for j in range(n)])
@contextmanager
def moving(name,origin,duration,pose):
 global geo
 old=geo;geo=defaultdict(lambda:[[],[]]);yield
 root=obj(name,None);root.rotation_mode='QUATERNION';root.empty_display_size=.22
 for c,(v,f) in geo.items():
  if not f:continue
  me=bpy.data.meshes.new(name+c);me.from_pydata([(x-origin[0],y-origin[1],z-origin[2]) for x,y,z in v],[],f);me.materials.append(mat(c));me.update()
  ob=obj(name+' · '+c,me);ob.parent=root
 geo=old
 frames=[];N=int(duration*8);prev=None
 for j in range(N+1):
  pos,rot=pose(j/N);q=rot if isinstance(rot,Quaternion) else Euler(rot).to_quaternion()
  if prev and prev.dot(q)<0:q.negate()
  prev=q;root.location=pos;root.rotation_quaternion=q
  root.keyframe_insert(data_path='location',frame=1+j*3);root.keyframe_insert(data_path='rotation_quaternion',frame=1+j*3)
  frames.append([round(float(a),6) for a in [pos[0],pos[2],-pos[1],q.x,q.z,-q.y,q.w]])
 tracks[root.name]=frames
 action=root.animation_data.action
 for layer in action.layers:
  for st in layer.strips:
   for bag in st.channelbags:
    for fc in bag.fcurves:
     fc.modifiers.new('CYCLES')
     for k in fc.keyframe_points:k.interpolation='LINEAR'
def stamp(x,y,z,w,d,h,c,rot=0):
 box(x,y,z,w,d,h,c,rot)

control=[(-22,-13,2.1),(-25.12,-8.65,2.6),(-29,0,3.8),(-28,8,5),(-22,16,6.4),(-16,23,8),(-6,26,9.6),(4,26,9.8),(12,24,9.35),(19,21,8.45),(25,18,7.03),(30,14,5.73),(32,10,4.65),(32,5,3.73),(32,0,3.02),(27,-7,2.5),(23,-12,2),(17,-15,1.75),(9,-17,1.65),(1,-18,1.55),(-9,-19,1.55),(-12,-16,1.65),(-9,-11,1.94),(0,-7,2.2)]
K=[0,2,4,6,9,15,17,20,23];path=spline(control,18)
sites=[(-29,-15,2.1,6.2),(-37,1,3.8,7.4),(-29,20,6.4,6),(-7,34,9.6,7),(23,30,13.55,5.5),(37.65,-7,2.5,7),(17,-23,1.75,7),(-9,-25,1.55,5),(0,0,2.2,9)]
names=['烛窗初遇','暖翠花房','鎏金旋梦','云岭双城','翠微禅雪','银杏书洲','彩湾渔港','听涛杉径','星愿广场']
names2=['约会','国家植物园','欢乐谷','太舞小镇等','石景山等','通州等','大连等','日照','']
dates=['06.16','06.25 ＆ 10.05','06.28','07.04 – 07.05','11.14','09.25 – 09.27','09.03 – 09.05','10.31 – 11.01','12.25']
# terraced central valley, mountain chain, water channels
def smooth(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def shore(x):return -39.8+.0057*x*x+1.05*np.sin(x*.26)+1.3*np.cos(x*.13)
def river(x):return 5+7.15*smooth((21-x)/23)-4.1*smooth((-x-5)/31)+.52*np.sin(.32*x)*smooth((22-x)/9)
def rw(x):return 1.02+1.93*smooth((x+25)/51)
def level(x):return .055+1.59*smooth((22-x)/24)+1.28*smooth((-x-9)/33)
# x,y,foundation,width,depth,ridge rotation,wall height
village=[(-21,-4.45,2.45,4.8,4,.09,3.75),(-15.6,-4.45,2.37,4.4,4,.09,4.25),(-19.25,2.85,2.86,4.7,3.8,.09,3.8),
(-15.65,16.88,5.54,3.57,3.05,.2,3.6),(-10.5,18.1,5.6,4.6,4,.13,4.8),(-5,18.18,5.67,4.7,4,0,4.1),(4.6,18.15,5.62,4.5,3.8,-.15,4.4),(10.3,16.15,5.36,4.9,4,-.21,4.7),(16,13.89,4.92,4.3,3.9,-.25,3.9),
(12,-7.75,2.35,4.3,3.7,-.15,3.45),(17.6,-8.35,2.2,4.2,3.55,0,4.1),
(-33,-26.55,1.78,3.95,3.45,.1,3.86),(-28,-27.55,1.78,4.15,3.5,-.17,3.1),
]
ring=spline([(-9,-19,1.55),(-13.68,-18.83,1.6),(-18,-17.37,1.74),(-20.62,-15.38,1.92),(-22,-13,2.1)],18)
# centre line of the stepped garden path
TEMPLE=(-43.2,15.8,12.2,.40)
BELL=(-37.15,14.25,11.0)
GARDEN=(-36.,-8.2,3.36)
FOREST=(-40.25,-15.3,2.85)
DOORS=[(-24.04,-15.02,2.32),(-30.96,.46,3.946),(-25.44,16.58,6.43),(-7,29.38,9.702),(20.21,22.56,8.69),(32.19,-7,2.85),(18.63,-19.42,1.96),(-6,-23.72,2.14),(0,-5.91,2.34)]
THRESHOLDS=[(-24.74,-15.02,2.32),(-31.53,.46,3.946),(-26.07,17.06,6.43),(-7,29.73,9.702),(20.43,23.,8.69),(32.53,-7,2.85),(18.63,-20.10,1.96),(-6,-24.13,2.14),(0,-5.67,2.34)]
def curbOpening(x,y):
 if -25.0<x<-22.25 and abs(y+15.02)<1.13:return True
 for j in range(1,9):
  ax,ay,_=path[K[j]*18];bx,by,_=DOORS[j];dx=bx-ax;dy=by-ay;L=math.hypot(dx,dy)
  along=((x-ax)*dx+(y-ay)*dy)/L;lat=abs((x-ax)*dy-(y-ay)*dx)/L
  if .58<along<L+.61 and lat<(1.02 if j==7 else .93):return True
 return False
stairLine=spline([(-42.28,13.59,12.61),(-42.6,12.3,11.55),(-44.1,11.35,10.3),(-46,10.68,8.6),(-47.54,10.49,7.38),(-48.47,9.83,6.54),(-48.6,8.91,5.84)],10)
village+=[(-23.45,2.73,3.16,3.74,3.2,.09,3.5),(-15.05,2.85,2.94,3.39,3,.09,3.7),(14.6,-3.15,2.47,3.6,3.15,-.13,3.68),(19.08,-3.15,2.61,3.9,3,-.13,3.67),(16.82,1.12,2.82,4.21,3.23,-.13,3.52),(-36.92,-23.13,1.89,3.67,3.34,.32,3.71),(-23.7,-25.9,1.66,3.46,3.2,-.07,3.1)]

bazaar=[(-10.1,-2.7,2.2,1.83),(-10.2,1.6,2.2,1.45),(-8.45,5.5,2.28,1.01),(-4.85,8.48,2.4,.51),(4.7,7.75,2.42,-.56),(8.5,5.1,2.26,-1.1),(10.32,1.44,2.2,-1.48),(10.24,-2.57,2.2,-1.86)]
def terrain(x,y):
 x=np.asarray(x);y=np.asarray(y);r=np.hypot(x,y)
 h=2+.18*np.sin(.55*x)*np.cos(.31*y)+.24*np.cos(.17*x+.4*y)+np.maximum(0,y)*.19
 for X,Y,H,W in [(-47,8,9,7),(-39,26,13,8),(-26,38,15,8),(-15,44,10,7),(0,44,17,7),(11,43,11,6),(27,37,17,7),(39,25,13,7),(46,15,7,6)]:
  h+=H*np.exp(-((x-X)**2+(y-Y)**2)/W**2)
 # ridges and softly eroded snow, with an independent mask for each outcrop
 a=x+.95*np.sin(.51*y)+.48*np.sin(x+y);b=y+1.25*np.sin(.47*x)
 ridge=np.zeros_like(x,dtype=float)
 for f,amp in [(.57,2.88),(1.14,1.39),(2.45,.69),(4.59,.3),(7.44,.105)]:
  ridge+=amp*(.46-np.abs(.58*np.sin(f*(a+.32*b))+.42*np.cos(f*(.52*a-b))))
 h+=ridge*smooth((r-29)/13)*smooth((y+4)/16)
 h+=.39*np.sin(.82*x+.45*y)*smooth((r-31)/12)

 for X,Y,H,W in sites+[(9,34,10.4,5.7),(-43.2,15.8,12.03,4.2),(17,-22,1.75,10),(-11,-29,1.68,7.3),(-19,-29,1.65,5.8),(-4,-27,1.75,5),(26.82,36.17,16.8,3.8)]:
  h+=(H-h)*smooth((W+3-np.hypot(x-X,y-Y))/3.6)
 for X,Y,Z,W,D,A,_ in village+[(x1,y1,z1,3.15,2.4,a1,2) for x1,y1,z1,a1 in bazaar]:
  dx=x-X;dy=y-Y
  dif=np.maximum(np.abs(dx*cos(A)+dy*sin(A))-W*.5,np.abs(dy*cos(A)-dx*sin(A))-D*.5)
  h+=(Z-.05-h)*smooth((2.15-dif)/1.88)
 h+=(1.55-h)*smooth((-y-20)/8)*smooth((x+39)/8)*smooth((4-x)/6)
 h+=(2.14-h)*smooth((11-r)/3)
 # flatten the two sides of the sloping market street
 dist=np.full(np.shape(x),1e6);base=dist*0
 for X,Y,Z in np.vstack([path[::2],ring[::2]]):
  d=(x-X)**2+(y-Y)**2
  base=np.where(d<dist,Z,base);dist=np.minimum(d,dist)
 h+=(base-.19-h)*smooth((6.3-np.sqrt(dist))/4.65)
 h+=(base-.21-h)*smooth((8.4-np.sqrt(dist))/2.5)*smooth((x-21)/4)*smooth((y-9)/2)*smooth((22-y)/3)
 h-=smooth((-y+shore(x)+1.05)/2.85)*(h+1.6)
 h+=(-.9-h)*smooth((-y-25)/1.35)*smooth((x-3)/4)*smooth((30-x)/5)
 # grade the banks into a continuous stream and leave a bed under the two bridges
 dy=np.abs(y-river(x))
 h+=(level(x)-1.18-h)*smooth((rw(x)+1.14-dy)/1.86)
 h+=((7.9+np.clip((y-23.22)*1.12,0,5.15))-h)*smooth((3.48-np.abs(x-21.45))/1.49)*smooth((y-21.7)/1.52)*smooth((28.5-y)/.86)
 h-=smooth((1.55-np.abs(x-22.4+(y-19.5)*.5))/1.15)*smooth((4-np.abs(y-19.5))/2)*2.9
 h+=(3.66+np.clip((y-4.4)*.15,0,.27)-h)*smooth((5.92-np.abs(x+45.6))/1.53)*smooth((2.91-np.abs(y-3.86))/1.19)
 h+=(5.34+np.clip((x+48.65)*.69,0,5.84)+np.clip((y-10.4)*.95,0,1.08)-h)*smooth((6.92-np.abs(x+44.54))/1.8)*smooth((3.68-np.abs(y-10.31))/1.58)*smooth((dy-rw(x))/.72)
 h+=(10.38-h)*smooth((8.91-np.abs(x-9.56))/2.15)*smooth((5.25-np.abs(y-32.27))/1.83)
 h+=(9.57-h)*smooth((8.86-np.abs(x+6.9))/1.72)*smooth((5.32-np.abs(y-33.7))/1.79)
 # planted slope below the running rails and side lawn for bumper cars
 h+=(8.28+np.clip((y-26)*1.07,0,9.9)+.36*np.sin(x*1.17)-h)*smooth((10.48-np.abs(x+29))/3)*smooth((7.82-np.abs(y-31.4))/2.95)
 h+=(9.12-h)*smooth((4.95-np.abs(x+18.68))/1.56)*smooth((3.65-np.abs(y-27.93))/1.75)
 h+=(np.minimum(h,16.45)-h)*smooth((17.35-np.abs(x-1))/2.48)*smooth((3.93-np.abs(y-38.4))/1.91)
 h+=(2.48-h)*smooth((5.14-np.abs(x-46.76))/1.51)*smooth((5.42-np.abs(y+6.65))/1.76)
 # cut the slope beneath the steps, including the two landings
 for sx,sy,sz in stairLine[::2]:
  h-=np.maximum(h-(sz-.41),0)*smooth((1.36-np.hypot(x-sx,y-sy))/.53)
 h-=np.maximum(h-(3.48+.36*np.clip(y-3.6,0,5.4)),0)*smooth((1.55-np.abs(x+48.6))/.41)*smooth((3.45-np.abs(y-6.36))/.64)
 h-=np.maximum(0,h-3.58)*smooth((4.35-np.abs(x+45.65))/1.1)*smooth((1.16-np.abs(y-3.6))/.5)
 # keep the gallery slope clear
 h=np.minimum(h,19.6+6*smooth((y-41.1)/4.8)+14*smooth((np.abs(x)-16)/7))

 h+=(1.92-h)*smooth((7.83-np.abs(x-34))/1.46)*smooth((6.7-np.abs(y+20.57))/1.44)
 h+=((2.02+(y-6.84)*.078)-h)*smooth((2.46-np.abs(x))/1.18)*smooth((y-6.85)/.9)*smooth((16.22-y)/.94)*smooth((dy-rw(x))/.9)
 h=np.minimum(h,6.28+34*smooth((np.hypot(x+29,y-20)-4.45)/6.6))
 for j in range(2):
  blur=(np.roll(h,-1,1)+np.roll(h,1,1)+np.roll(h,-1,0)+np.roll(h,1,0)+4*h)/8
  blur[-1]=(np.roll(h[-1],1)+np.roll(h[-1],-1)+2*h[-1])/4
  h+=(blur-h)*smooth((y-25.)/11)*smooth((r-34)/9)
 # Raised/graded ground under the garden and the temple bell; extend snow slopes seamlessly into the bases.
 for X,Y,H,R,B in [(*GARDEN,2.83,.85),(*FOREST,2.74,.95),(*BELL,1.8,2.0)]:
  w=smooth((R+B-np.hypot(x-X,y-Y))/B)
  h+=(H-.18-h)*w
 X,Y,Z,A=TEMPLE
 dx=x-X;dy=y-Y
 dif=np.maximum(np.abs(dx*cos(A)+dy*sin(A))-3.77,np.abs(dy*cos(A)-dx*sin(A))-2.35)
 h+=(Z-.18-h)*smooth((1.9-dif)/1.9)
 for sx,sy,sz in stairLine[::2]:
  h-=np.maximum(h-(sz-.33),0)*smooth((1.42-np.hypot(x-sx,y-sy))/.58)
 # Flatten the immediate approach in the snow but leave the road height and terrain outside the walkway intact.
 for j,(end,threshold) in enumerate(zip(DOORS,THRESHOLDS)):
  start=path[K[j]*18];ex,ey,ez=end;dx=ex-start[0];dy=ey-start[1];L=math.hypot(dx,dy)
  u=((x-start[0])*dx+(y-start[1])*dy)/(L*L)
  lat=np.abs((x-start[0])*dy-(y-start[1])*dx)/L
  q=np.clip(u,0,1)
  target=start[2]+.08+(ez-start[2]-.08)*q-.25
  mask=smooth((1.40-lat)/.41)*smooth((u-.16)/.19)*smooth((1.31-u)/.23)
  h+=(target-h)*mask
 # Cut the snow terrain underneath the transparent conservatories (snow remains on the outer roof only).
 for j in range(3):
  X=-37.38+(j-1)*3.84
  mask=smooth((2.01-abs(x-X))/.24)*smooth((4.10-abs(y-1))/.26)
  h+=(np.minimum(h,3.51)-h)*mask
 # The restaurant porch is squared to its door, not to the curving road. Build up the snow under the foundation.
 mask=smooth((1.15-np.abs(y+15.02))/.32)*smooth((x+24.88)/.32)*smooth((-22.72-x)/.32)
 h+=(2.03-h)*mask
 # Clear the entire seafront circular platform and the connection beneath the paved walk.
 # The snow remains on the natural slope and rocks outside the retaining wall.
 promenade=smooth((4.55-np.hypot(x-34.,y+30.65))/.48)
 h-=np.maximum(0,h-1.43)*promenade
 access=smooth((1.94-np.abs(x-34.))/.22)*smooth((1.16-np.abs(y+27.20))/.24)
 h-=np.maximum(0,h-1.48)*access
 return h
group('00 · 胡桃木底座与海湾')
cyl(0,0,-4.6,54.3,3.9,dark,54.3,192);cyl(0,0,-.7,54,.625,'163e55',54,192)
# A dense but lightweight circular sea surface gives gentle wave displacement everywhere.
NN=192;NR=70;WV=[(0,0,0)];WF=[]
for j in range(1,NR+1):
 r=54*j/NR
 WV.extend([(r*cos(k*2*pi/NN),r*sin(k*2*pi/NN),0) for k in range(NN)])
 for k in range(NN):
  a=(j-1)*NN+1+k;b=(j-1)*NN+1+(k+1)%NN
  WF.append((0,a,b) if j==1 else (a-NN,a,b,b-NN))
mesh(sea,WV,WF)
for z in [-4.4,-1,-.24]:cyl(0,0,z,54.4,.13,gold,n=192)
for j in range(380):
 x=rr(-44,44);y=rr(-53,-27)
 if (y<shore(x)-.68 or (8<x<25 and y<-27)) and x*x+y*y<52**2:_=(rr(.16,1.7),rr(.025,.095),random.choice(['52809a','366982','316785','7195aa']),rr(-.1,.1))
# surface follows the creek as it descends toward the east
Q=[]
for X in np.linspace(-53.9,53.9,410):
 for k in [-1,1]:
  Y=river(X)+k*(rw(X)+.7);A=math.copysign(min(abs(X),sqrt(53.92**2-Y*Y)),X)
  Q.append((A,Y,level(X)))
plane([Q[i^1] for i in range(len(Q))],2,'97b8d0')
for i in range(340):
 X=rr(-51,52);Y=river(X)+rr(-.72,.72)*rw(X)
 _=(rr(.14,.78),random.choice(['396b80','65899d','98bbcb']))
flush('冬湾')
group('01 · 连续雪坡与群山')
a,r=np.meshgrid(np.arange(512)*2*pi/512,np.linspace(.01,53.95,185))
x=r*np.cos(a);y=r*np.sin(a);h=terrain(x,y)
V=list(zip(x.flat,y.flat,h.flat))+[(i,j,-.74) for i,j in zip(x[-1],y[-1])]
F=[(i,i+1 if i%512!=511 else i-511,(i+1 if i%512!=511 else i-511)+512,i+512) for i in range(512*185)]
me=bpy.data.meshes.new('雪山地表');me.from_pydata(V,[],[f[::-1] for f in F]);me.update()
for c in [snow,rock,'8196b0',dark,'eac381','cd995d','b58554']:me.materials.append(mat(c))
for p in me.polygons:
 p.use_smooth=True;p.material_index=3 if p.index>=512*184 else (0 if p.normal.z>.63 else (2 if p.normal.z>.43 else 1))
 if p.index<512*184:
  xx,yy,zz=p.center
  if -29.4<xx<3.4 and yy<-30.48+1.12*sin(xx*.51)+.63*cos(xx*.87) and zz>-.3:p.material_index=4 if zz>1.35 else 5 if zz>.65 else 6
obj('雪谷地形',me)
def floor(x,y,heights=h):
 j=round(min(184,np.hypot(x,y)*184/53.95));i=round(atan2(y,x)*512/(pi*2))%512;return float(heights[j,i])
group('02 · 雪橇道路与千荷泻露桥')
P=path.copy()
# offset each side of the road along the local normal
D=np.gradient(P,axis=0);norm=np.stack([-D[:,1],D[:,0],0*D[:,0]],1);norm/=np.linalg.norm(norm,axis=1)[:,None]
def strip(a,b,lift,c):
 A=P+a*norm+[0,0,lift];B=P+b*norm+[0,0,lift]
 if c==snow:
  for j in range(len(P)-1):
   M=(A[j]+B[j]+A[j+1]+B[j+1])*.25
   if not curbOpening(M[0],M[1]):mesh(c,[tuple(A[j]),tuple(B[j]),tuple(B[j+1]),tuple(A[j+1])],[(0,1,2,3)])
 else:plane([tuple(v) for pair in zip(A,B) for v in pair],2,c)
strip(1.75,-1.75,.08,road)
for i in [-1,1]:
 strip(i*1.62+.11,i*1.62-.11,.115,snow);strip(i*.62+.045,i*.62-.045,.105,'d0dce7')
for i in range(216,253):
 p=P[i];q=P[i+1]
 for k in [-1,1]:
  a=p+norm[i]*1.77*k;b=q+norm[i+1]*1.77*k
  def wave(y):return 1.15+.48*cos((y-5)*1.03)
  tube(a,b,.24,slate);tube(a+[0,0,wave(a[1])],b+[0,0,wave(b[1])],.095,light)
  tube(a,a+[0,0,wave(a[1])],.05,white)
  tube(a-[0,0,.38+1.55*((a[1]-5)/5)**2],b-[0,0,.38+1.55*((b[1]-5)/5)**2],.23,white)
  for tier in range(3):
   def petal(m):
    t=(m-216)/37;w0=sin(t*pi)**2
    return P[m]+k*norm[m]*(1.86+(.86+tier*.61)*w0)+np.array([0,0,.35+w0*(1.05-tier*.71+.73*cos(3*pi*t+tier*.86))])
   L=petal(i);R=petal(i+1)
   tube(L,R,.143,'f0f3ee',n=12)
   if tier==0:tube(L+[0,0,.091],R+[0,0,.091],.068,light)
   if tier==2:mesh('b1c8cf',[a-[0,0,.21],b-[0,0,.21],R,L],[(0,1,2,3)])
for y0 in [1,9]:box(32,y0,1.5,3.65,.6,3,slate)
for j in range(46,62):
 for k in [-1,1]:
  x1=P[j]+k*1.83*norm[j];x2=P[j+1]+k*1.83*norm[j+1]
  tube(x1+[0,0,.72],x2+[0,0,.72],.076,wood)
  tube(x1-[0,0,.12],x2-[0,0,.12],.18,wood)
  if j%3==1:tube(x1-[0,0,.22],x1+[0,0,.9],.085,wood);cyl(x1.x if hasattr(x1,'x') else x1[0],x1[1],x1[2]+.87,.11,.16,light)
# tangent merge into the main road at the beach and the cabin
D2=np.gradient(ring,axis=0);U=np.stack([-D2[:,1],D2[:,0],0*D2[:,0]],1);U/=np.linalg.norm(U,axis=1)[:,None]
def strip2(a,b,lift,c):
 A=ring+a*U+[0,0,lift];B=ring+b*U+[0,0,lift]
 plane([tuple(v) for pair in zip(A,B) for v in pair],2,c)
strip2(1.74,-1.74,.101,road)
for k in [-1,1]:
 strip2(k*.62+.045,k*.62-.045,.126,'d0dce7')
 for j in range(21,68):
  a=ring[j]+U[j]*k*1.62;b=ring[j+1]+U[j+1]*k*1.62
  M=(a+b)*.5
  if not curbOpening(M[0],M[1]):tube(a+[0,0,.101],b+[0,0,.101],.102,snow)
cu=bpy.data.curves.new('滨海环线','CURVE');cu.dimensions='3D';s2=cu.splines.new('POLY');R2=np.vstack([path[:361],ring[1:-1]]);s2.points.add(len(R2)-1);s2.points.foreach_set('co',np.column_stack((R2,np.ones(len(R2)))).astype('f').ravel());s2.use_cyclic_u=True;obj('闭合环镇路',cu)
flush('雪路与荷桥')
group('03 · 雪橇轨迹与停靠点')
curve=bpy.data.curves.new('按弧长行驶','CURVE');curve.dimensions='3D';s=curve.splines.new('POLY');s.points.add(len(P)-1)
for t,p in zip(s.points,P):t.co=(*p,1)
obj('Sleigh • 01 → 09',curve)
for j,i in enumerate(K):obj(str(j+1)+' · '+names[j]+' | 靠站',None).location=P[i*18]
legacyStreetSites=[]
plazaStreetSites=[]
def lamp(x,y,z):
 gx,gy,_=GARDEN;d=math.hypot(x-gx,y-gy)
 if d<3.38:
  # The entire lantern, cap and base must be clear of the conservatory.
  a=atan2(y-gy,x-gx);x=gx+3.42*cos(a);y=gy+3.42*sin(a);z=floor(x,y)-.15
 legacyStreetSites.append((float(x),float(y),float(z)))
def tree(x,y,z,H):fir(x,y,z,H)
def house(x,y,z,w,d,H,c,mode=0):
 box(x,y,z+H/2-.3,w,d,H+.6,c);box(x,y,z+.18,w+.24,d+.24,.49,slate)
 for k in [-1,1]:
  box(x+k*(w/2-.11),y,z+H*.5,.18,d+.08,H,dark)
  for i in range(max(2,int(w/1.5))):
   X=x+(i+.5-max(2,int(w/1.5))/2)*w/max(2,int(w/1.5))
   for row in range(max(1,round(H/2.4))):
    Z=z+(.86+row*(H-1.43) if y<-20 and x>0 and H>3.6 else .87 if y<-20 and x>0 else (row+.54)*H/max(1,round(H/2.4)));Y=y+k*(d/2+.035)
    box(X,Y,Z,.95,.1,1.28,dark);box(X,Y+k*.06,Z,.78,.05,1.09,light)
    box(X,Y+k*.09,Z,.055,.04,1.1,wood);box(X,Y+k*.09,Z+.12,.82,.04,.05,wood)
  for a in [-.25,.25]:
   box(x+k*(w/2+.03),y+a*d,z+H*.55,.1,.83,1.27,light)
  if mode==0:
   for u,cc in [(0,wood),(.18,snow)]:box(x,y+k*d*.25,z+H+d*.14+u,w+.8,d*.63+.42,.22,cc,0,-k*.51)
  else:
   for u,cc in [(0,slate),(.15,snow)]:box(x+k*w*.25,y,z+H+w*.19+u,d+.62,w*.66+.3,.2,cc,pi/2,k*.65)
 if mode:
  for k in [-1,1]:
   yy=y+k*(d/2+.01);mesh(c,[(x-w/2,yy,z+H),(x+w/2,yy,z+H),(x,yy,z+H+w*.38)],[(0,1,2) if k<0 else (2,1,0)])
   box(x,yy,z+H+.37,.5,.13,.57,light)
 else:
  for k in [-1,1]:
   xx=x+k*w/2;mesh(c,[(xx,y-d/2,z+H),(xx,y+d/2,z+H),(xx,y,z+H+d*.28)],[(2,1,0) if k<0 else (0,1,2)])
def temple(x,y,z,w):
 box(x,y,z+.15,w+1,w*.63,.6,rock);box(x,y,z+1.7,w*.84,w*.46,3,red)
 for k in range(-4,5):
  if abs(k)>=2:
   box(x+k*w*.091,y-w*.234,z+1.8,w*.068,.1,1.9,light)
   cyl(x+k*w*.105,y-w*.286,z+.34,.114,2.93,red)
 # Central bay: recessed dark frame surrounds actual lacquered door leaves instead of a window.
 dw=w*.285;fy=y-w*.246;bh=2.18;bot=z+.45
 box(x,fy+.025,bot+bh*.5,dw+.25,.20,bh+.22,'542b25')
 for side in [-1,1]:
  X=x+side*dw*.245
  box(X,fy-.075,bot+bh*.5,dw*.48,.13,bh,'74322d')
  # Carved raised lower panels, gold nail heads and upper Chinese-style lattice.
  box(X,fy-.156,bot+.48,dw*.385,.052,.72,'984c36')
  for k in [-1,1]:
   box(X+k*dw*.17,fy-.186,bot+.48,.045,.04,.76,'59382d')
  for zz in [.135,.82]:box(X,fy-.192,bot+zz,dw*.38,.045,.055,'b77a43')
  box(X,fy-.155,bot+1.51,dw*.365,.045,.96,'d6a564')
  for i in range(-2,3):box(X+i*dw*.069,fy-.19,bot+1.51,.035,.042,.94,'603e30')
  for zz in [1.06,1.30,1.56,1.82,1.97]:box(X,fy-.193,bot+zz,dw*.36,.042,.038,'603e30')
  for i in range(3):
   for k in range(3):orb(X+(i-1)*dw*.105,fy-.205,bot+.24+k*.19,.026,.019,.026,'c18b49',10,6)
  # Round bronze ring-pull, vertical orientation against the timber leaf.
  cx=x+side*dw*.065
  points=[(cx+.075*cos(a),fy-.212,bot+1.06+.075*sin(a)) for a in np.linspace(0,2*pi,19)]
  line(points,.018,'c89253',8);orb(cx,fy-.206,bot+1.145,.035,.025,.035,'b78747',10,8)
 for side in [-1,1]:
  box(x+side*(dw*.5+.07),fy-.03,bot+bh*.5,.16,.24,bh+.15,'8e3f32')
  cyl(x+side*dw*.65,y-w*.286,z+.34,.11,2.93,red)
 box(x,fy-.047,bot+bh+.065,dw+.41,.27,.17,'38625d')
 box(x,fy-.17,bot+.035,dw+.12,.23,.07,'c5a176')
 # Stone porch overlaps both the plinth and uppermost stair; its top is exactly the door threshold.
 box(x,y-w*.315-.23,z+.36,max(1.95,dw+.37),.78,.18,'a8b3bc')
 box(x,y-w*.315-.23,z+.10,max(1.95,dw+.37),.78,.40,rock)

 for k in [-1,1]:
  for layer,c in [(0,slate),(.18,snow)]:
   V=[]
   for j in range(8):
    t=j/7
    for i in range(25):
     u=i/12-1;V.append((x+u*w*(.36+.24*t),y+k*t*w*.39,z+3+layer+w*.21*(1-t)**2+.69*u**6*t))
   if k<0:V=V[::-1] if False else [V[j*25+i] for j in range(8) for i in range(24,-1,-1)]
   plane(V,25,c)
 for k in [-1,1]:
  for layer,c in [(0,slate),(.18,snow)]:
   V=[]
   for j in range(8):
    t=j/7
    for i in range(17):
     u=i/8-1
     V.append((x+k*w*(.36+.24*t),y+u*t*w*.39,z+3+layer+w*.21*(1-t)**2+.69*t*(.42+.58*u**6)))
   if k>0:V=[V[j*17+i] for j in range(8) for i in range(16,-1,-1)]
   plane(V,17,c)
  for side in [-1,1]:
   line([(x+k*w*(.36+.24*t),y+side*t*w*.39,z+3+w*.21*(1-t)**2+.69*t+.20) for t in np.linspace(0,1,12)],.067,slate)
  for u in np.linspace(-1,1,17):
   cyl(x+k*.60*w,y+u*.39*w,z+2.91+.69*(.42+.58*u**6),.069,.155,'557570',.098)
 box(x,y,z+3.25+w*.21,w*.8,.32,.32,slate)
 for k in range(-4,5):
  if abs(k)<2:continue
  xx=x+k*w*.091
  for n in [-1,0,1]:box(xx+n*w*.018,y-w*.234-.061,z+1.82,.027,.048,1.88,wood)
  for t in [1.06,1.32,2.37,2.63]:box(xx,y-w*.234-.072,z+t,w*.071,.047,.036,wood)
  cyl(x+k*w*.105,y-w*.286,z+2.71,.156,.138,gold)
 for k in [-1,1]:
  for j in range(33):
   u=j/16-1
   cyl(x+.596*w*u,y+k*w*.39,z+2.91+.69*u**6,.074,.161,'557570',.104)
  for j in [-1,1]:
   xx=x+.512*w*j;yy=y+k*.355*w
   tube((xx,yy,z+3.28),(xx,yy,z+2.91),.027,gold)
   orb(xx,yy,z+2.73,.176,.176,.228,red,16,10)
   cyl(xx,yy,z+2.48,.11,.081,light);cyl(xx,yy,z+2.32,.035,.15,gold)
  box(x,y+k*w*.277,z+2.96,w*.96,.22,.174,'31615a')
# Local frames keep details aligned with street fronts
def frame(X,Y,Z,A,fn,*args):
 global geo
 parent=geo;geo=defaultdict(lambda:[[],[]]);smokeStart=len(smokeSites) if 'smokeSites' in globals() else 0
 fn(*args)
 if 'smokeSites' in globals():
  for j in range(smokeStart,len(smokeSites)):
   x,y,z,r=smokeSites[j];smokeSites[j]=[X+x*cos(A)-y*sin(A),Y+x*sin(A)+y*cos(A),Z+z,r]
 local=geo;geo=parent
 for c,(verts,faces) in local.items():
  mesh(c,[(X+x*cos(A)-y*sin(A),Y+x*sin(A)+y*cos(A),Z+z) for x,y,z in verts],faces)
def festoon(a,b,dip=.45,N=14):
 Pts=[]
 for i in range(N+1):
  t=i/N;x,y,z=Vector(a).lerp(Vector(b),t);z-=4*t*(1-t)*dip
  Pts.append((x,y,z));cyl(x,y,z-.13,.053,.105,light if i%4 else gold,.067,6)
 line(Pts,.018,dark,4)
def window(x,y,z,w,h):
 box(x,y,z,w+.22,.14,h+.23,dark);box(x,y-.08,z,w,.05,h,light)
 for u in [-1,0,1]:box(x+.46*w*u,y-.135,z,.055,.073,h,wood)
 for v in [-1,1]:box(x,y-.14,z+.25*h*v,w,.065,.054,wood)
 box(x,y-.13,z-h*.5-.09,w+.32,.34,.1,snow)
smokeSites=[]
def chimney(x,y,z,w,d,H,c='884a3b',rimScale=1.22):
 t=min(w,d)*.19
 def hollow(Z,hh,W,D,C,wall=t):
  box(x,y+(D-wall)*.5,Z+hh*.5,W,wall,hh,C)
  box(x,y-(D-wall)*.5,Z+hh*.5,W,wall,hh,C)
  box(x+(W-wall)*.5,y,Z+hh*.5,wall,D-2*wall,hh,C)
  box(x-(W-wall)*.5,y,Z+hh*.5,wall,D-2*wall,hh,C)
 n=max(3,round(H/.19))
 for j in range(n):
  hh=H/n;hollow(z+j*hh,hh-.012,w,d,c if j%3 else '9c5e47')
  if j>0:hollow(z+j*hh-.015,.024,w+.012,d+.012,'6d4538',t*.84)
 # projecting masonry rim, snow only on stone walls, not over flue opening
 rw0=w*rimScale;rd0=d*rimScale
 tw=(rw0-w+2*t)*.5
 hollow(z+H,.12,rw0,rd0,'a08c79',tw)
 hollow(z+H+.12,.065,rw0+.025,rd0+.025,snow,tw+.012)
 # dark lining below the roofline, not a false cap
 innerW=w-2*t;innerD=d-2*t
 hollow(z+H-.26,.25,innerW+.030,innerD+.030,'3d2d2a',.017)
 smokeSites.append([x,y,z+H+.185,min(innerW,innerD)])
def gable(w,d,h,c):
 # timber frame, snow skirt and two stepped eaves
 box(0,0,h/2-.39,w,d,h+.78,c);box(0,0,-1.27,w+.11,d+.09,2.61,rock)
 box(0,0,.11,w+.08,d+.08,.29,rock)
 for k in [-1,1]:
  y=k*(d/2+.006)
  mesh(c,[(-w/2,y,h),(w/2,y,h),(0,y,h+w*.374)],[(0,1,2) if k<0 else (2,1,0)])
  for dz,col in [(0,wood),(.16,snow)]:
   box(k*w*.25,0,h+.19*w+dz,d+.61,w*.625+.65,.185,col,pi/2,k*.65)
  box(k*(w*.5-.08),0,h*.5,.158,d+.11,h,dark)
  for i in [-1,1]:
   box(k*(w*.5+.023),i*d*.23,h*.54,.12,.74,1.01,dark)
   box(k*(w*.5+.053),i*d*.23,h*.54,.11,.58,.87,light)
   box(k*(w*.5+.108),i*d*.23,h*.54,.064,.062,.9,wood)
 Y=-d*.5-.04
 for j in [-1,1]:window(j*w*.301,Y,h*.38,w*.23,h*.36)
 box(0,Y,1,.93,.18,2.1,dark);box(0,Y-.11,.95,.72,.1,1.88,'844233')
 window(0,Y-.18,1.42,.5,.52);window(0,Y,h+.4,.65,.63)
 box(0,Y-.03,h-.12,w,.18,.16,wood)
 box(0,Y-.27,.12,1.38,.54,.28,rock)
 for j in range(3):
  top=.19-j*.10
  box(0,Y-.57-j*.21,top-.35,1.38+.12*j,.24,.70,rock)
  box(0,Y-.57-j*.21,top-.039,1.38+.12*j,.245,.078,ice)
 box(0,Y-.37,2.28,1.59,.85,.14,snow,0,.23)
 chimney(-w*.27,.71,h+w*.32-1,.55,.63,1.96,'8b4e3b',1.31)
 festoon((-w/2,Y-.29,h-.24),(w/2,Y-.29,h-.24),.23,11)
def lodge(idx,W,D,H,col):
 global geo
 backup=geo;geo=defaultdict(lambda:[[],[]]);smokeStart=len(smokeSites)
 gable(W,D,H,col);trim(W,D,H)
 Y=-D*.5
 if idx%3==0:
  for k in [-1,1]:
   tube((0,Y-.167,H+W*.36),(k*.48*W,Y-.167,H),.082,wood)
   box(k*W*.32,Y-.21,H*.61,.91,.29,.13,'693a2f')
  for k in [-1,0,1]:box(k*.675,Y-.085,H+.35,.095,.14,.64,dark)
 elif idx%3==1:
  balcony(0,Y-.16,H-.06,W*.64)
  for k in [-1,1]:
   box(k*W*.44,Y-.08,1.57,.155,.205,1.8,'376451')
 else:
  for k in range(9):box((k-4)*W*.104,Y-.446,2.475,W*.104,.93,.126,red if k%2 else white,0,.41)
  for u in [-1,1]:cyl(u*W*.44,Y-.8,0,.055,2.29,wood)
 # nonuniform scale across typologies
 sx=[.79,.729,.752,.79][idx%4];sy=.735;sz=[.729,.76,.69,.806,.713][idx%5]
 parts=geo;geo=backup
 for j in range(smokeStart,len(smokeSites)):
  x,y,z,r=smokeSites[j];smokeSites[j]=[x*sx,y*sy,z*sz,r*min(sx,sy)]
 for c,(vs,fs) in parts.items():mesh(c,[(x*sx,y*sy,z*sz) for x,y,z in vs],fs)
def booth(c):
 box(0,0,.07,3.04,2.34,.28,wood);box(0,.98,1.27,2.84,.12,2.35,c)
 for u in [-1,1]:
  for v in [-1,1]:box(u*1.35,v*.95,1.2,.12,.12,2.3,dark)
  box(0,u*.58,2.63,3.26,1.53,.19,c,0,-u*.53);box(0,u*.58,2.76,3.34,1.53,.12,snow,0,-u*.53)
 for x in [-.9,0,.9]:window(x,.86,1.4,.62,1.25)
 box(0,-.85,.55,2.8,.38,.99,c);box(0,-.89,1.1,3,.58,.12,white)
 for i in range(8):
  x=-1.18+i*.33
  box(x,-.87,1.31,.24,.24,.28,[red,green,wood,gold][i%4]);box(x,-.87,1.32,.052,.26,.3,white)
 festoon((-1.45,-1.18,2.36),(1.45,-1.18,2.36),.19,10)
humans=defaultdict(lambda:[[],[]])
def crowd(x,y,z,a,c):
 global geo
 old=geo;geo=humans
 crowdPts.append((x,y,z))
 def figure():
  for i in [-1,1]:
   cyl(.105*i,0,0,.076,.46,dark,n=6);box(.105*i,-.042,.075,.155,.244,.145,dark)
   tube((i*.178,0,.88),(i*.27,-.08,.57),.078,c)
  cyl(0,0,.32,.253,.64,c,.19,10);cyl(0,0,.88,.226,.12,white)
  cyl(0,0,1,.153,.238,'dcac86',.17,10)
  cyl(0,0,1.19,.2,.21,c,.048,10);cyl(0,0,1.17,.205,.068,white);cyl(0,0,1.38,.06,.087,white)
 frame(x,y,z,a,figure);geo=old
def shop(W,C):
 box(0,0,.56,W,2.55,3.92,C)
 for x in [-W*.415,0,W*.415]:box(x,-1.36,1.29,.118,.15,2.58,red)
 for x in [-.216,.216]:window(W*x,-1.31,1.33,.305*W,1.31)
 for k in [-1,1]:
  box(0,k*.83,2.85,W+.032,1.93,.14,slate,0,-k*.37)
  box(0,k*.83,2.97,W+.039,1.93,.105,snow,0,-k*.37)
  for j in range(11):
   X=W*(j/11-.47);tube((X,0,3.25),(X,k*1.73,2.61),.049,slate, n=6)
  x=k*W*.365
  cyl(x,-1.67,1.89,.161,.42,red,.16);cyl(x,-1.67,1.84,.126,.08,light)
  cyl(x,-1.67,2.28,.023,.29,dark)
 box(0,-1.53,.39,W,.53,.74,wood);box(0,-1.57,.825,W,.55,.12,white)
 for j in range(8):cyl((j-3.5)*W/9,-1.55,.88,.107,.18,[red,gold,green][j%3],.087)
def fir(x,y,z,H):
 pinePts.append((x,y,z,H))
def spruce(H,seed,hero=False):
 rand=random.Random(seed);rnd=rand.uniform
 cyl(0,0,-.26,H*.027,H*1.05,'573b2a',.015,12)
 levels=24 if hero else 10
 for j in range(levels):
  t=j/levels;Z=H*(.119+.845*t)
  count=int((26-13*t) if hero else (12-5*t))
  for k in range(count):
   A=2*pi*k/count+2.406*j+rnd(-.109,.109)
   R=H*(.258 if not hero else .279)*(1-t)**.81*rnd(.79,1.11)
   X,Y=cos(A),sin(A);W=R*(.218 if hero else .367)
   h0=Z+rnd(-.023,.02)*H
   shade=rand.choice(['102c27','193931','264c3b','17392f'])
   def pt(u,v):
    q=R*u;w=v*W
    return (q*X-w*Y,q*Y+w*X,h0+H*(.073 if not hero else .035)*(1-u)-.109*R*sin(u*2.93)+.035*R*abs(v))
   def tuft(a,b,width,c,top):
    ax,ay,az=a;bx,by,bz=b
    ux=bx-ax;uy=by-ay;l=math.hypot(ux,uy)+.0001
    x0=ax+.34*ux;y0=ay+.34*uy;z0=az*.66+.34*bz
    V=[a,(x0-uy/l*width,y0+ux/l*width,z0),b,(x0+uy/l*width,y0-ux/l*width,z0),(x0,y0,z0+top),(x0,y0,z0-top*.34)]
    mesh(c,V,[(0,4,1),(1,4,2),(2,4,3),(3,4,0),(0,1,5),(1,2,5),(2,3,5),(3,0,5)])
   tuft(pt(.015,0),pt(1.08,0),W*.83,shade,W*.78)
   for u in ([.29,.49,.67,.81] if hero else [.42,.68]):
    for v in [-1,1]:
     a=pt(u-.2,0);b=pt(min(1.1,u+.29),v*(1-u)*rnd(1.05,1.78))
     tuft(a,b,W*(1-u)*.89,shade,W*.46)
     if hero:
      for z0 in range(3):
       f=.26+.21*z0
       ax,ay,az=Vector(a).lerp(Vector(b),f)
       tuft((ax,ay,az),(ax+.22*X-.097*Y*v,ay+.22*Y+.097*X*v,az+rnd(.085,.25)),.064,rand.choice([shade,'365836']),.083)
   if rnd(0,1)<(.66 if hero else .91):
    aa=pt(.11,0);bb=pt(rnd(.78,1.02),0)
    lift=W*.83
    tuft((aa[0],aa[1],aa[2]+lift*.54),(bb[0],bb[1],bb[2]+lift*.33),W*.85,rand.choice([snow,'c8d8e6','d7e5f0']),W*.55)
   if hero and j<22:
    if k%2==0:
     a,b,d=pt(.956,0);orb(a,b,d-.104,.115,.115,.142,rand.choice([gold,red,'b52f25','dfa76a']),10,6)
    for m in range(3):
     a,b,d=pt(rnd(.65,1.045),rnd(-.43,.43))
     orb(a,b,d+.095,.064,.064,.068,light,6,4)
 if hero:
  for j in range(10):
   Q=[]
   for k in range(111):
    t=(j+k/110)/10;A=2*pi*10*t
    r=H*.265*(1-t)**.83*(1+.039*sin(9*A))
    Z=H*(.112+.857*t)-.132*sin(7*A)
    a=(r*cos(A),r*sin(A),Z);Q.append(a)
    if k%2==0:orb(*a,.084,.084,.086,light,7,4)
   line(Q,.019,gold,5)
def placeforest():
 global geo
 keep=geo;cache={};geo=defaultdict(lambda:[[],[]])
 for n in range(4):
  spruce(4,n+22)
  parts=[]
  for c,(v,f) in geo.items():
   me=bpy.data.meshes.new('松枝'+str(n)+c);me.from_pydata(v,[],f);me.materials.append(mat(c));me.update()
   for p in me.polygons:p.use_smooth=True
   parts.append(me)
  cache[n]=parts;geo.clear()
 geo=keep
 for n,(X,Y,Z,H) in enumerate(pinePts):
  if min((X-u)**2+(Y-v)**2 for u,v,z in crowdPts)<(.31*H+.43)**2:continue
  if min((X-u)**2+(Y-v)**2 for u,v,z,a in seats)<(1.07+.155*H)**2:continue
  if any(abs(X-u)<W*.47+.203*H and abs(Y-v)<D*.47+.203*H for u,v,_,W,D,_,_ in village):continue
  if min((X-u)**2+(Y-v)**2 for u,v,z in ring)<(1.84+.211*H)**2:continue
  if math.hypot(X+4.14,Y+23.21)<2.41 or math.hypot(X+36,Y+8.2)<3.25 or math.hypot(X+37.15,Y-14.25)<2.25 or math.hypot(X+40.25,Y+15.3)<2.85 or (-39<X<-35.2 and -14.5<Y<-8.2):continue
  tx,ty,tz,ta=TEMPLE
  dx=X-tx;dy=Y-ty;canopy=.32*H+.23
  lx=abs(dx*cos(ta)+dy*sin(ta));ly=abs(-dx*sin(ta)+dy*cos(ta))
  if lx<3.91+canopy and ly<2.73+canopy:continue
  blocked=False
  for tx,ty,w,ta in [(23.73,29.94,9,-.46),(26.82,36.17,6.2,-.46)]:
   dx=X-tx;dy=Y-ty
   if abs(dx*cos(ta)+dy*sin(ta))<w*.61+canopy and abs(-dx*sin(ta)+dy*cos(ta))<w*.40+canopy:blocked=True
  if blocked:continue
  if math.hypot(X-BELL[0],Y-BELL[1])<1.92+canopy:continue
  if math.hypot(X-GARDEN[0],Y-GARDEN[1])<2.77+canopy:continue
  if math.hypot(X-FOREST[0],Y-FOREST[1])<2.24+canopy:continue
  if min(math.hypot(X-a,Y-b) for a,b,_ in stairLine[::2])<.85+canopy:continue
  if -52<X<-38 and 2<Y<12:continue
  if math.hypot(X+24.15,Y+17.26)<2.2:continue
  if -39<X<-13 and 23<Y<38 and not (X<-21 and Y>27 and H<3.21):continue
  if X>40 and -12<Y<0:continue
  for me in cache[n%4]:
   ob=obj('雪林%03d'%n,me);ob.location=(X,Y,Z);ob.rotation_euler.z=n*2.409;ob.scale=(H*.25,)*3
def station(j):group('%02d · '%(j+11)+names[j])
station(0)
# Full-depth restaurant with open picture windows and a private table
box(-29,-15,2.12,8.24,5.24,.45,rock)
box(-29,-15,2.39,8.07,5.05,.14,'935635')
for j in range(13):
 Z=2.53+j*.22
 for X,Y,W,D in [(-29,-12.56,8,.22),(-32.9,-15,.22,5),(-25.09,-15,.19,5),(-29,-17.43,8,.17)]:
  if Y==-17.43 and 2<=j<11:
   for m in range(4):box(-32.87+m*2.58,Y,Z,.26,D,.221,wood)
  elif X==-25.09 and 2<=j<11:
   for m in [-1,0,1]:box(X,-15+m*2.36,Z,W,1.39 if m==0 else .29,.221,wood)
  else:box(X,Y,Z,W,D,.221,['825234','895636','73452e'][j%3])
for X in [-31.58,-29,-26.42]:
 box(X,-17.514,3.86,2.28,.027,2.02,'91bbc6')
 for q in [-1,0,1]:box(X+q*1.12,-17.57,3.86,.07,.116,2.1,dark)
 for q in [-1,1]:box(X,-17.57,3.93+q*.93,2.39,.149,.12,white)
 box(X,-17.57,4.43,2.38,.118,.064,dark)
 box(X,-17.67,2.95,2.52,.47,.092,snow)
 for a in [-1,1]:
  box(X+.95*a,-17.38,3.85,.24,.1,1.87,red)
for Y in [-16.43,-13.57]:
 box(-24.98,Y,3.87,.03,1.43,1.99,'91bbc6')
 for i in [-1,0,1]:box(-24.95,Y+i*.711,3.91,.11,.058,2.04,wood)
 for i in [-1,1]:box(-24.91,Y,3.9+i*.95,.13,1.65,.097,white)
 box(-24.93,Y,4.44,.085,1.43,.07,dark)
for X in [-31.58,-29,-26.42]:
 cyl(X,-16.22,2.42,.128,.88,wood);cyl(X,-16.22,3.27,.676,.104,white,n=24)
 for a in [-1,1]:
  box(X+.86*a,-16.22,2.79,.45,.61,.66,'9c5941')
  box(X+1.04*a,-16.22,3.19,.082,.62,.84,red)
  cyl(X+.4*a,-16.22,3.38,.178,.035,snow,n=18);cyl(X+.22*a,-15.9,3.38,.045,.22,gold)
 cyl(X,-16.22,3.37,.066,.25,red);cyl(X,-16.22,3.61,.041,.111,light,.008)
 cyl(X,-16.22,4.7,.026,.82,dark);cyl(X,-16.22,4.45,.32,.32,light,.135,16)
 box(X,-12.71,3.91,2.29,.086,1.98,'d6a263')
 for k in range(5):box(X-1+k*.5,-12.78,3.95,.062,.076,2.01,wood)
for k in [-1,1]:
 X=-29+k*3.99
 mesh(wood,[(X,-17.5,5.21),(X,-12.5,5.21),(X,-15,7.12)],[(0,1,2) if k==1 else (2,1,0)])
 for j in [-1,1]:
  tube((X+.08*k,-15+2.51*j,5.21),(X+.08*k,-15,7.14),.11,dark)
 box(X+k*.08,-15,5.26,.16,5.21,.16,dark);box(X+k*.08,-15,6.11,.12,.14,1.79,dark)
 for dz,c in [(0,slate),(.183,snow)]:
  box(-29,-15+k*1.39,6.17+dz,8.74,3.49,.207,c,0,-k*.63)
 for j in range(27):
  X=-33.2+j*.321
  cyl(X,-15+2.815*k,5.34,.174,.119+rr(0,.059),snow,.12)
box(-29,-15,7.334,8.86,.26,.214,snow)
chimney(-31,-15.22,6.16,.84,.84,2.24,'904e39',1.20)
for X in [-32.6,-30.21,-27.74,-25.35]:cyl(X,-17.77,2.45,.102,2.92,wood)
for j in range(3):festoon((-32.6+j*2.4,-17.94,5.18),(-30.2+j*2.4,-17.94,5.18),.28,9)
box(-29,-17.88,2.5,7.9,1,.55,wood)

tree(-34,-16,2.1,4.3)
box(-24.92,-15,3.19,.18,1.33,2.21,dark);box(-24.79,-15,3.26,.11,1.12,2.16,'995134');box(-24.7,-15,3.68,.09,.69,.82,light)
for k in [-1,1]:cyl(-23.94,-15+k*.97,2.13,.078,2.51,wood)
box(-24.45,-15,4.61,1.53,2.18,.18,wood);box(-24.45,-15,4.77,1.53,2.18,.14,snow)
flush('木屋餐厅')
station(1)
for j in range(3):
 X=-37.38+(j-1)*3.84;H=[1.80,2.65,2.05][j]
 for k in [-1,1]:box(X+k*1.90,1,4.8,.032,8,2.1,'86bbba')
 for i in range(9):
  Y=-3+i
  arc=[(X+1.91*cos(t),Y,5.85+H*sin(t)) for t in np.linspace(0,pi,13)]
  line(arc,.069,white)
  if i<8:
   plane([v for p in arc for v in [tuple(Vector(p)+Vector((0,1,0))),p]],2,'86bbba')
  if i in [0,8]:
   for p in arc[1:-1]:tube((p[0],Y,3.83),p,.046,white)
   mesh('86bbba',arc,[tuple(range(13)) if i==0 else tuple(reversed(range(13)))])
   for l in range(5):box(X+(l-2)*.72,Y,4.9,.69,.052,1.93,'86bbba')
  for a in [-1,1]:cyl(X+1.90*a,Y,3.8,.067,2.2,white)
 for a in [-1,0,1]:box(X+a*1.35,1,5.87+H*(1 if a==0 else .708),.12,8.22,.13,snow)
 # Two raised soil beds and an unobstructed warm-toned central path.
 box(X,1,3.91,3.76,7.91,.13,'71513a')
 box(X,1,4.00,.68,7.77,.065,'c2a98c')
 for q in [-1,1]:
  box(X+q*1.10,1,4.02,1.37,7.70,.18,'674d35')
  box(X+q*.43,1,4.06,.11,7.74,.19,'a18869')
 # Warm white suspended strips, supported beneath the roof rather than floating on the glass.
 for q in [-1,1]:
  box(X+q*1.08,1,5.72,.13,7.50,.10,'42675a')
  box(X+q*1.08,1,5.642,.095,7.44,.067,light)
  for yy in [-2.70,1.0,4.70]:
   tube((X+q*1.08,yy,5.73),(X+q*1.08,yy,5.85+H*.81),.028,'698177',n=8)
 def leafBlade(U,V,Z,A,L,width,rise,c):
  pts=[]
  for k0 in range(9):
   t=k0/8;r=width*sin(pi*t);z0=Z+rise*sin(t*pi*.65)-.12*t*t
   for d in [-1,1]:pts.append((U+L*t*cos(A)+d*r*sin(A),V+L*t*sin(A)-d*r*cos(A),z0))
  plane(pts,2,c)
 for n in range(5):
  Y=-2.25+n*1.57;u=X+(-.88 if n%2 else .88)
  planted=(n%2==0 or j==1 and n!=3)
  if not planted:
   cyl(u,Y,4.1,.32,.22,'b16d4e',.40,n=16)
   cyl(u,Y,4.31,.39,.055,'72513c',.37,n=18)
  before={c:len(vf[0]) for c,vf in geo.items()}
  if j==0:
   # Palm house: textured slender trunks and long, curved fronds.
   ht=1.58+.26*(n%3);tube((u,Y,4.28),(u+.11,Y+.08,4.28+ht),.067,'826749',.046,10)
   for m in range(8):
    A=m*pi/4+n*.37;leafBlade(u+.11,Y+.08,4.28+ht,A,.97+.15*sin(m*2),.19,.29,['39714e','54794c','385e43'][m%3])
    tube((u+.11,Y+.08,4.28+ht),(u+.11+.84*cos(A),Y+.08+.84*sin(A),4.30+ht),.021,'68894b',.011,6)
   for m in range(6):leafBlade(u,Y,4.36,m*pi/3,.56,.10,.23,'506c42')
  elif j==1:
   # Desert greenhouse: barrel and column cacti, agave and succulent rosettes.
   if n%2==0:
    orb(u,Y,4.69,.31,.29,.44,'4f825d',24,14)
    cyl(u,Y,4.31,.135,1.32,'437451',.11,18)
    for d in [-1,1]:
     tube((u,Y,4.80),(u+d*.29,Y,4.98),.111,'568b5e',.087,14)
     cyl(u+d*.29,Y,4.96,.091,.47,'568b5e',.055,14)
    for m in range(8):
     A=m*pi/4;line([(u+.14*cos(A),Y+.14*sin(A),4.42+k*.12) for k in range(10)],.018,'7c9b6b',6)
   else:
    for m in range(15):leafBlade(u,Y,4.33,m*2.40,.48+.17*(m%3),.083,.34,['4f826c','799d72','a2b27a'][m%3])
    orb(u,Y,4.68,.085,.083,.095,'eab87b')
  else:
   # Flower house: low leaf clusters, red poinsettias and pink/cream orchid sprays.
   for m in range(9):leafBlade(u,Y,4.35,m*2.4,.43+.12*(m%3),.14,.24,['436746','5f8b52','476b4c'][m%3])
   for m in range(4):
    A=m*2.4;xx=u+.20*cos(A);yy=Y+.20*sin(A);zz=4.87+.16*(m%2)
    tube((u,Y,4.30),(xx,yy,zz),.023,'678654',.016,8)
    for k in range(5):
     a0=k*2*pi/5;orb(xx+.09*cos(a0),yy+.09*sin(a0),zz,.087,.072,.035,['b83452','e3a3be','f6ead4'][n%3],12,8)
    orb(xx,yy,zz+.026,.037,.037,.025,'e8b56b',10,6)
  if planted:
   # Lower the plant roots to the soil, without the previous artificial pot.
   for c,(verts,faces) in geo.items():
    start=before.get(c,0)
    verts[start:]=[(xx,yy,zz-.175) for xx,yy,zz in verts[start:]]
 for k in [-1,1]:box(X+k*1.90,1,4.48,.091,8,.075,white)
 box(X,1,3.77,3.83,8.02,.18,rock)
 box(X,1,5.78,.085,8.08,.071,'658679')
 for A in [-1.64,1.64]:box(X+A,1,5.74,.097,7.76,.091,light)
for k in [-1,1]:box(-31.62,.48+k*.37,4.94,.114,.673,2.22,'436661');box(-31.54,.48+k*.37,5.29,.053,.524,1.19,'d6a353')
TX,TY,TZ,TA=TEMPLE
frame(TX,TY,TZ,TA,temple,0,0,0,6.3)
for j in range(3):box(TX,TY,TZ-.46+.20*j,7.93-.34*j,5.21-.32*j,.25,rock,TA)
box(TX,TY,TZ-.67,7.2,4.72,1.25,rock,TA)
# Path is terraced across the slope before it crosses the botanical creek
stairs=stairLine.copy()
for j in range(len(stairs)-1):
 A=stairs[j];B=stairs[j+1];d=B-A;ang=atan2(d[1],d[0]);w=np.linalg.norm(d[:2])
 X,Y,Z=(A+B)*.5
 box(X,Y,Z-.41,w+.18,1.45,.79,rock,ang)
 box(X,Y,Z,w+.12,1.41,.091,ice,ang)
 for k in [-1,1]:
  if j%3==0:cyl(X-.62*k*sin(ang),Y+.62*k*cos(ang),Z,.061,.63,wood)
  if j%9==0 and j>=9:cyl(X-.62*k*sin(ang),Y+.62*k*cos(ang),Z+.58,.118,.26,light)
  if j: tube(lastEdge[k],(X-.62*k*sin(ang),Y+.62*k*cos(ang),Z+.56),.05,wood)
  if j==0 and k==-1:lastEdge={}
  lastEdge[k]=(X-.62*k*sin(ang),Y+.62*k*cos(ang),Z+.56)
for j in range(27):
 Y=9.01-j*.208;Z=5.85-j*.078
 box(-48.6,Y,Z-.137,1.52,.212,.29,wood)
 for k in [-1,1]:
  X=-48.6+k*.74
  if j%5==0:cyl(X,Y,Z-.5,.064,1.27,dark)
  if j:tube((X,Y+.208,Z+.828),(X,Y,Z+.75),.043,red)
for j in range(27):
 X=-48.64+j*.23;box(X,3.62,3.75,.237,1.45,.22,ice)

for i in range(6):tree(-41+i*1.6,-4.6,3.8,rr(1.1,2))
# Rose garden: a small stone circle with an open pergola, snowy rose beds and an axial path.
GX,GY,GZ=GARDEN
cyl(GX,GY,GZ-.29,2.65,.51,rock,n=64);cyl(GX,GY,GZ+.22,2.54,.13,'b8a999',n=64)
loop(GX,GY,GZ+.29,2.48,'d0b795',.065,64)
def rose(X,Y,Z,C):
 for k in range(7):
  a=k*2*pi/7;orb(X+.09*cos(a),Y+.09*sin(a),Z,.096,.069,.05,C,12,8)
 for k in range(4):
  a=k*pi/2+.4;orb(X+.043*cos(a),Y+.043*sin(a),Z+.054,.056,.040,.044,'c86077' if C=='9a3141' else 'f4aabd',12,8)
 orb(X,Y,Z+.075,.035,.035,.032,C,12,8)
for k in range(8):
 a=k*pi/4
 X=GX+1.86*cos(a);Y=GY+1.86*sin(a)
 cyl(X,Y,GZ+.32,.43,.47,'a97a58',.36,n=18)
 cyl(X,Y,GZ+.79,.375,.05,'634934',.36,n=18)
 for n in range(6):
  b=a+n*pi/3;U=X+.22*cos(b);V=Y+.22*sin(b);h0=.44+.17*(n%3)
  tube((X,Y,GZ+.82),(U,V,GZ+.82+h0),.027,'35543b',.019,8)
  for l in [-1,1]:orb(X+.14*cos(b)+l*.08*sin(b),Y+.14*sin(b)-l*.08*cos(b),GZ+.92+h0*.44,.13,.06,.032,'4d7045',12,8)
  rose(U,V,GZ+.82+h0,'9a3141' if k%2 else 'de7994')
for j in range(6):
 a=j*pi/3;X=GX+1.36*cos(a);Y=GY+1.36*sin(a)
 cyl(X,Y,GZ+.13,.09,2.26,'526044',n=10)
 tube((X,Y,GZ+2.34),(GX,GY,GZ+2.97),.062,'526044')
 loop(X,Y,GZ+2.32,.16,gold,.02,16)
loop(GX,GY,GZ+2.39,1.37,'526044',.065,48);orb(GX,GY,GZ+3.01,.13,.13,.16,gold)
for k in range(6):
 a=k*pi/3;X=GX+1.37*cos(a);Y=GY+1.37*sin(a)
 for j in range(4):orb(X+.09*cos(j),Y+.09*sin(j),GZ+2.28+.05*j,.085,.08,.073,'a84451' if j%2 else 'c87d83',12,8)
 cyl(X,Y,GZ+2.13,.055,.14,light,n=12)
# The existing rose pergola is protected inside an octagonal glass winter house.
R=2.64;wall=GZ+2.43;bottom=GZ+.31;roofH=1.22;N=24
glassCol='86bbba';frameCol='456459'
def domePt(a,t):return (GX+R*cos(t*pi/2)*cos(a),GY+R*cos(t*pi/2)*sin(a),wall+roofH*sin(t*pi/2))
for k in range(N):
 a=k*2*pi/N;b=(k+1)*2*pi/N
 A=(GX+R*cos(a),GY+R*sin(a),bottom);B=(GX+R*cos(b),GY+R*sin(b),bottom)
 C=(B[0],B[1],wall);D=(A[0],A[1],wall)
 mesh(glassCol,[A,B,C,D],[(0,1,2,3)])
 tube(A,D,.045,frameCol,n=8);tube(A,B,.055,frameCol,n=8);tube(D,C,.065,frameCol,n=8)
 for t0 in [.52]:
  tube((A[0],A[1],bottom+(wall-bottom)*t0),(B[0],B[1],bottom+(wall-bottom)*t0),.032,frameCol,n=8)
 for j in range(7):
  u=j/7;v=(j+1)/7
  mesh(glassCol,[domePt(a,u),domePt(b,u),domePt(b,v),domePt(a,v)],[(0,1,2,3)])
  if k%2==0:tube(domePt(a,u),domePt(a,v),.048,frameCol,n=8)
 if k%3==0:
  orb(GX+(R-.06)*cos(a),GY+(R-.06)*sin(a),wall-.10,.064,.064,.071,light,10,6)
  tube(D,(D[0],D[1],D[2]+.08),.057,snow,n=8)
for t in [.38,.72]:
 loop(GX,GY,wall+roofH*sin(t*pi/2),R*cos(t*pi/2),frameCol,.043,N)
loop(GX,GY,wall,R+.01,frameCol,.077,64)
# Enclosed rose house illumination: six hanging lamps on the inner roof skeleton.
for q in range(6):
 a=q*pi/3;x=GX+1.68*cos(a);y=GY+1.68*sin(a)
 roofZ=wall+roofH*sqrt(max(0,1-(1.68/R)**2))
 tube((x,y,roofZ-.03),(x,y,GZ+2.32),.025,frameCol,n=8)
 cyl(x,y,GZ+2.15,.12,.18,light,.105,n=12)
 cyl(x,y,GZ+2.33,.15,.085,frameCol,.045,n=12)
 orb(x,y,GZ+2.13,.082,.082,.065,'ffb958',12,8)

cyl(GX,GY,wall+roofH,.11,.16,gold,.04,n=16)
orb(GX,GY,wall+roofH+.18,.10,.10,.10,light,12,8)
# Double doors framed into the east / garden path side, with handles and grounded sill.
A=.48;dx=cos(A);dy=sin(A);tx=-dy;ty=dx;cx=GX+(R+.025)*dx;cy=GY+(R+.025)*dy
for k in [-1,1]:
 x=cx+tx*k*.38;y=cy+ty*k*.38
 box(x,y,bottom+1.05,.065,.72,2.04,glassCol,A)
 for side in [-1,1]:cyl(x+tx*side*.35+dx*.055,y+ty*side*.35+dy*.055,bottom,.043,2.14,frameCol,n=8)
 orb(x-tx*k*.27+dx*.11,y-ty*k*.27+dy*.11,bottom+1.01,.068,.068,.068,gold,12,8)
box(cx+dx*.10,cy+dy*.10,bottom+.012,.57,1.64,.15,'d4cbb6',A)
# Two warm entry lanterns mounted to the jamb, not to the glass.
for side in [-1,1]:
 x=cx+tx*side*.90+dx*.09;y=cy+ty*side*.90+dy*.09
 tube((x-dx*.10,y-dy*.10,bottom+1.61),(x+dx*.13,y+dy*.13,bottom+1.61),.036,frameCol,n=8)
 cyl(x+dx*.13,y+dy*.13,bottom+1.35,.105,.22,light,n=8);cyl(x+dx*.13,y+dy*.13,bottom+1.57,.13,.09,frameCol,.036,n=8)
for j in range(9):
 t=j/8;x=GX+2.92+t*2.61;y=GY+1.51+t*1.29;z0=floor(x,y)+.07
 box(x,y,z0,.40,1.02,.15,'b9c1c4',.47)
# Recluse temple bell: open timber bell pavilion alongside the sleeping Buddha hall.
BX,BY,BZ=BELL
box(BX,BY,BZ-.36,2.64,2.64,.74,rock);box(BX,BY,BZ+.018,2.45,2.45,.085,'c8d7df')
for a in [-1,1]:
 for b in [-1,1]:cyl(BX+a*.97,BY+b*.97,BZ,.108,2.48,red,n=16)
for a in [-1,1]:
 box(BX,BY+a*.95,BZ+2.40,2.3,.15,.21,wood)
 box(BX+a*.95,BY,BZ+2.40,.15,2.3,.21,wood)
for a in [-1,1]:
 box(BX,BY+a*.63,BZ+2.70,2.63,1.49,.16,slate,0,-a*.35)
 box(BX,BY+a*.63,BZ+2.83,2.63,1.49,.105,snow,0,-a*.35)
tube((BX,BY,BZ+2.42),(BX,BY,BZ+1.93),.045,leather if 'leather' in globals() else dark)
for z0,r0,r1 in [(0.53,.58,.45),(.68,.45,.40),(.92,.40,.36),(1.24,.36,.27),(1.54,.27,.18)]:
 cyl(BX,BY,BZ+z0,r0,.28,'8c7447',r1,n=32)
loop(BX,BY,BZ+.55,.58,gold,.033,40);loop(BX,BY,BZ+1.37,.33,'bfa26e',.022,40)
cyl(BX,BY,BZ+.41,.06,.14,dark)
# The beam is a suspended bell striker (not a horizontal bar passing through the bell).
box(BX,BY-.42,BZ+2.32,.135,1.61,.16,wood)
tube((BX,BY-.55,BZ+1.02),(BX,BY-1.40,BZ+1.02),.101,'8f5634',.115,n=20)
for yy in [BY-.68,BY-1.22]:
 tube((BX,yy,BZ+2.26),(BX,yy,BZ+1.08),.028,'b5a07a',n=8)
 for q in [-1,1]:tube((BX+q*.075,yy,BZ+1.07),(BX+q*.075,yy,BZ+.97),.025,'b5a07a',n=8)
orb(BX,BY-1.42,BZ+1.02,.108,.07,.108,'ad754c',16,10)
# Forest hideaway: intimate octagonal timber lookout, bench, evergreen lanterns and trail.
FX,FY,FZ=FOREST
cyl(FX,FY,FZ-.18,2.10,.38,rock,n=16)
cyl(FX,FY,FZ+.19,1.93,.13,'a6724f',n=16)
for k in range(8):
 a=(k+.5)*pi/4;x=FX+1.62*cos(a);y=FY+1.62*sin(a)
 cyl(x,y,FZ+.25,.092,2.18,wood,n=12)
 if k%2==0:cyl(x,y,FZ+2.12,.118,.26,light,n=12);cyl(x,y,FZ+2.38,.15,.14,dark,.04,n=12)
for k in range(8):
 a=(k+.5)*pi/4;b=a+pi/4
 v1=(FX+2.20*cos(a),FY+2.20*sin(a),FZ+2.52);v2=(FX+2.20*cos(b),FY+2.20*sin(b),FZ+2.52);top=(FX,FY,FZ+3.58)
 mesh(wood,[v1,v2,top],[(0,1,2)]);mesh(snow,[tuple(Vector(v1)+Vector((0,0,.12))),tuple(Vector(v2)+Vector((0,0,.12))),(FX,FY,FZ+3.73)],[(0,1,2)])
 tube(v1,v2,.063,wood, n=8)
orb(FX,FY,FZ+3.76,.10,.10,.16,gold,12,8)
for k in [-1,1]:box(FX+k*.96,FY+.32,FZ+.59,.56,.96,.13,wood);box(FX+k*.96,FY+.75,FZ+.90,.56,.10,.55,wood)
for k in range(21):
 t=k/20;X=FX+2.1+2.15*t;Y=FY+1.4+4.8*t
 Z=floor(X,Y)+.05
 box(X,Y,Z,.51,.86,.12,'a49d91',.70)
 if k in (3,10):lamp(X-1.13,Y-.48,Z-.10)
# Garland and golden ornaments on the forest pavilion eaves.
for j in range(8):
 a=(j+.5)*pi/4;b=a+pi/4
 festoon((FX+1.78*cos(a),FY+1.78*sin(a),FZ+2.34),(FX+1.78*cos(b),FY+1.78*sin(b),FZ+2.34),.10,4)
# A tiny festive snowman stands by the woodland path and away from the sleigh.
for sx,sy in [(FX+2.57,FY+.64),(GX-3.39,GY-.36)]:
 sz=floor(sx,sy)+.02
 orb(sx,sy,sz+.37,.34,.33,.37,snow,20,13);orb(sx,sy,sz+.83,.26,.25,.29,snow,18,12);orb(sx,sy,sz+1.20,.205,.20,.22,snow,18,12)
 cyl(sx,sy,sz+1.06,.224,.092,red,n=20);box(sx+.14,sy-.18,sz+.89,.18,.065,.29,red,.18)
 cyl(sx,sy,sz+1.39,.25,.055,dark,n=20);cyl(sx,sy,sz+1.44,.16,.21,dark,n=20)
 for x in [-.076,.076]:orb(sx+x,sy-.185,sz+1.24,.026,.019,.027,dark,10,8)
 tube((sx,sy-.18,sz+1.18),(sx,sy-.32,sz+1.16),.045,'db8b49',.008,10)
flush('温室与卧佛寺')
station(2)
x,y,z=-29,20,6.4
cyl(-29,20,5.65,4.12,.73,wood,n=64)
def pony(i):
 c=white if i%4 else 'c89262'
 orb(0,0,0,.238,.56,.23,c,18,10)
 tube((0,.32,.015),(0,.508,.473),.173,c,.121,14)
 orb(0,.571,.462,.148,.228,.164,c,14,9)
 orb(0,.739,.399,.115,.147,.107,c)
 for k in [-1,1]:
  tube((k*.091,.47,.565),(k*.129,.466,.755),.055,c,.007)
  orb(k*.134,.61,.49,.025,.025,.029,dark)
  for l in [-1,1]:
   mid=(k*.166,l*.357+.123*k,-.292)
   tube((k*.148,l*.31,-.026),mid,.075,c,.053)
   tube(mid,(k*.174,l*.413+.125*k,-.594),.054,c,.044)
   cyl(k*.174,l*.413+.125*k,-.635,.061,.081,dark)
 line([(0,-.45,.076),(0,-.614,.01),(0,-.65,-.23),(0,-.74,-.318)],.068,'874830')
 for j in range(5):orb(0,.246+j*.04,.18+.075*j,.135,.073,.11,'884834')
 orb(0,-.05,.178,.269,.259,.1,red if i%4 else green)
with moving("旋转木马",(-29,20,6.4),20,lambda t:((-29,20,6.4),(0,0,2*pi*t))):
 for r,u,H,c,v in [(4,0,.48,red,4),(3.87,.48,.18,gold,3.87),(.58,.5,4.5,red,.58),(4.25,4,.56,red,4.25),(4.4,4.56,2.45,red,.32),(.33,7,.86,gold,.01)]:cyl(x,y,z+u,r,H,c,v,48)
 for i in range(24):
  a=i*pi/12;u,v=cos(a),sin(a);X=x+3*u;Y=y+3*v
  tube((x+.3*u,y+.3*v,z+7),(x+4.4*u,y+4.4*v,z+4.57),.055,light)
  cyl(x+4.21*u,y+4.21*v,z+4.07,.11,.31,light)
  if i%2:continue
  cyl(X,Y,z+.5,.054,3.6,gold);frame(X,Y,z+1.83+.18*cos(a*3),a,pony,i)
  for k in range(5):
   q=a+k*pi/30
   orb(x+4.19*cos(q),y+4.19*sin(q),z+4.02,.067,.067,.081,light)
 for h0 in [.21,.41,4.48]:cyl(x,y,z+h0,4.27 if h0>4 else 4.013,.066,gold,n=72)
def coaster(t):
 a=t*2*pi
 return Vector((-29+6.71*cos(a),30.48+4.18*sin(a),16.47+4.61*sin(a)+.92*sin(2*a-.41)+.42*cos(3*a)))
def railaxes(t):
 f=(coaster(t+.0001)-coaster(t-.0001)).normalized();v=Vector((-f.y,f.x,0)).normalized();v=Quaternion(f,-.15-.09*cos(t*4*pi))@v
 return f,v,f.cross(v)
curveP=[coaster(t/256) for t in range(257)]
for k in [-1,1]:line([p+k*.358*railaxes(j/256)[1] for j,p in enumerate(curveP)],.086,red,8)
line([p-.26*railaxes(j/256)[2] for j,p in enumerate(curveP)],.133,'833b38')
for j in range(80):
 t=j/80;p=coaster(t);f,v,w=railaxes(t)
 tube(p-.432*v-.082*w,p+.432*v-.082*w,.058,'d68b60')
 if j%5==0:
  foot=p-.3*w;Z=floor(foot.x,foot.y)-.63
  if Z<foot.z-.4:
   for side in [-1,1]:
    b=foot+side*v*.56;b.z=min(Z,floor(b.x,b.y)-.32)
    tube(b,foot+side*v*.26,.098,slate)
    tube(foot+side*v*.28,foot,.102,slate)
    tube(b,b+Vector((0,0,.72)),.21,rock)
   tube(foot,foot+.21*w,.145,slate)
# continuous arc-length table with higher speed on the downhill portion
sample=np.linspace(0,1,2001);pp=np.array([coaster(float(t)) for t in sample])
arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pp,axis=0),axis=1))]
tau=np.r_[0,np.cumsum(np.diff(arc)/np.sqrt(9+2.9*(max(pp[:,2])-pp[1:,2])))];tau/=tau[-1]
for i in range(5):
 def train(t):
  u=np.interp((t+.31)%1,tau,arc);t1=np.interp((u-1.4*i)%arc[-1],arc,sample)
  f,v,w=railaxes(t1);return coaster(t1),Matrix((f,v,w)).transposed().to_quaternion()
 with moving('过山车%02d'%i,(0,0,0),12,train):
  box(0,0,.345,.92,.993,.263,red if i%2 else 'bc583b')
  box(-.29,0,.675,.18,.93,.58,red);box(.38,0,.556,.109,.97,.24,gold)
  for k in [-1,1]:
   tube((0,k*.28,.193),(0,k*.436,.193),.11,dark,n=14)
   box(-.052,k*.213,.517,.52,.389,.12,dark)
   box(-.221,k*.213,.73,.15,.388,.46,dark)
   tube((.156,k*.212,.509),(.192,k*.212,.814),.028,slate)
   box(.184,k*.212,.794,.05,.35,.056,white)
  if i==0:box(.48,0,.42,.06,.83,.096,light)
flush('欢乐谷山轨')











def bump():
 box(-28,29,8.47,9.65,4.7,.58,rock)
 box(-28,29,8.8,9.45,4.55,.14,'5695a8')
 for k in [-1,1]:
  box(-28,29+k*2.21,9.04,9.5,.15,.41,red)
  box(-28+k*4.68,29,9.04,.16,4.46,.39,red)
  for j in range(5):
   X=-32.5+j*2.25;Y=29+2.18*k
   cyl(X,Y,8.87,.07,3.36,white)
   if j<4:festoon((X,Y,12.16),(X+2.25,Y,12.16),.24,7)
 for j in range(5):
  for k in [-1,1]:orb(-31.44+1.72*j,29+k*1.36,11.712,.168,.168,.133,light)
 for j in range(17):
  X=-32.6+j*.575
  for k in [-1,1]:box(X,29+1.23*k,12.35,.565,2.65,.147,'b23d46' if j%2 else white,0,-k*.235)
 for i in range(6):
  X=-31.06+3*(i%3)+.31*cos(i);Y=28.09+i//3*1.83
  cyl(X,Y,8.88,.71,.23,slate,n=16);cyl(X,Y,9.1,.6,.32,[red,'36769d','d19b36'][i%3],.5,16);cyl(X,Y,9.41,.37,.08,dark)
  box(X,Y+.24,9.63,.62,.19,.52,wood);cyl(X,Y+.4,9.41,.038,2.83,dark)
 for j in range(6):box(-27.98,26.4-j*.36,8.55-j*.34,1.82,.38,.59,ice)
def scaledBump():
 global geo
 backup=geo;geo=defaultdict(lambda:[[],[]]);bump();parts=geo;geo=backup
 for c,(vs,fs) in parts.items():mesh(c,[((x+28)*.64,(y-29)*.71,(z-8.6)*.84) for x,y,z in vs],fs)
frame(-18.68,27.93,9.12,.04,scaledBump)
flush('碰碰车灯棚')
def arch(x,y,z,w,h,trim=white,lit=light):
 r=w*.5;A=[(x-r,y,z)]+[(x-r*cos(t),y,z+h-r+r*sin(t)) for t in np.linspace(0,pi,15)]+[(x+r,y,z)]
 mesh(lit,A,[tuple(reversed(range(len(A))))]);line(A,.053,trim)
 box(x,y-.04,z+(h-r)*.5,.039,.067,h-r,trim);box(x,y-.041,z+h-r,w,.07,.044,trim)
def balcony(x,y,z,w):
 box(x,y-.32,z,w,.74,.12,wood);box(x,y-.68,z+.62,w,.077,.079,white)
 for i in range(int(w/.17)+1):box(x-w*.48+w*.96*i/int(w/.17),y-.67,z+.32,.058,.052,.61,wood)
 for k in [-1,1]:box(x+k*w*.48,y-.32,z+.62,.07,.74,.074,wood)
def roof(x,y,z,w,d,s=.57):
 for k in [-1,1]:
  for u,c in [(0,wood),(.16,snow)]:
   box(x+k*w/4,y,z+u+math.tan(s)*w*.25,d+.51,w*.5/cos(s)+.45,.171,c,pi/2,k*s)
  tube((x+k*w*.51,y-d/2-.31,z),(x,y-d/2-.31,z+math.tan(s)*w*.5),.085,dark)
 box(x,y,z+w*.5*math.tan(s)+.19,.19,d+.62,.14,snow)
def faceclock(x,y,z,r):
 for k,(sca,c) in enumerate([(1.18,dark),(1.1,gold),(.99,white)]):tube((x,y-k*.046,z),(x,y-.045-k*.046,z),r*sca,c,n=48)
 for j in range(12):
  a=j*pi/6;tube((x+.76*r*sin(a),y-.16,z+.76*r*cos(a)),(x+.94*r*sin(a),y-.16,z+.94*r*cos(a)),.024,dark)
 for a,L in [(-pi/3,.55),(pi/3,.78)]:
  tube((x,y-.19,z),(x+r*L*sin(a),y-.19,z+r*L*cos(a)),.036,dark)
 tube((x,y-.2,z),(x,y-.26,z),.073,gold)
station(3)
# Taiwoo: a shared plinth and roof line interrupted by an integrated clock bay
box(-6.9,33.75,9.32,13.86,5.12,1.29,rock)
for X,W,H in [(-11.06,5.14,5.32),(-2.93,4.96,4.62)]:
 house(X,33.8,9.92,W,4.29,H,'9b684d' if X<-7 else 'be8b68',1)
 for k in [-1,1]:
  box(X+.43*k*W,31.48,9.91+H*.5,.18,.34,H,wood)
  tube((X+W*.41*k,31.18,10),(X+k*.86,31.18,12.28),.125,wood)
 balcony(X,31.39,12.36,W-.12)
 box(X,31.06,12.13,W-.06,1,.17,'754936')
 festoon((X-W/2,30.59,12.15),(X+W/2,30.59,12.15),.22,17)
X=-6.94
box(X,33.31,12.82,3.13,4.73,6.22,'905b42')
for j in range(13):
 for k in range(5):
  box(X+(k-2)*.61,30.915,10.18+j*.349,.582,.064,.316,['ad7a5f','885340','b38b69','875a4c'][(j*3+k)%4])
for k in [-1,1]:window(X+k*.76,30.83,13.99,.56,1)
arch(X,30.78,9.96,1.6,2.23,wood)
box(X,33.31,16.56,3.22,4.73,3.14,'e9d6ad')
for z0 in [14.96,17.89]:box(X,33.31,z0,3.43,4.92,.16,wood)
faceclock(X,30.92,16.46,1.01)
for y0 in [30.94,35.68]:
 mesh('d1b083',[(X-1.6,y0,18.04),(X+1.6,y0,18.04),(X,y0,19.14)],[(0,1,2)])
box(X,30.87,18.54,.107,.11,1.03,dark)
roof(X,33.31,18.07,3.51,5,.56)
for j in range(5):box(X,30.6-j*.211,9.86-j*.048,2.82,.218,.16,ice)
# Fulong: terraced warm ivory arcades, a belvedere and frozen pond
for X,W,H in [(5.15,3.48,5.85),(9.55,5.26,4.91),(14,3.57,5.64)]:
 box(X,34.06,10.23, W,4.15,1.05,rock);box(X,34.06,10.48+H*.5,W,4,H,'e2c7a7')
 for k in [-1,1]:
  box(X+k*(W*.5-.11),32,10.48+H*.5,.17,.21,H,'a98355')
  for j in range(2):window(X+k*W*.23,31.93,13.36+j*1.57,.75,.99)
 N=round(W/1.64)
 for j in range(N):arch(X+W*((j+.5)/N-.5),31.92,10.62,1.22,1.84,'b68150')
 for h0 in [12.69,14.31]:balcony(X,31.87,h0,W-.15)
 for z0 in [10.56,10.5+H]:
  box(X,34,z0,W+.11,4.35,.17,white)
 box(X,34,10.71+H,W+.16,4.42,.25,slate)
 box(X,34,10.92+H,W+.19,4.49,.19,snow)
 if W<4:
  for j in range(2):box(X+(-1 if j else 1)*W*.504,34,13.45,.07,1.16,1.54,light)
  for k in [-1,1]:box(X+k*W*.25,34,11.35+H,4.38,W*.56,.21,'7c4640',pi/2,k*.44)
cyl(9.55,33.64,15.65,1.08,1.76,'c98b55',n=8)
for j in range(8):
 a=j*pi/4;cyl(9.55+cos(a),33.64+sin(a),16.51,.144,.83,light)
cyl(9.55,33.64,17.41,1.5,1.66,slate,.12,8);cyl(9.55,33.64,19.03,.062,.65,gold)
for r,Z,c in [(1.06,10.55,snow),(1,10.585,'74a4b9')]:
 mesh(c,[(9.5+6.27*r*cos(a),29.65+1.33*r*sin(a),Z) for a in np.arange(64)*pi/32],[tuple(range(64))])
for j in range(25):
 X=4.1+j*.45;Y=29.57+.65*sin(.74*j)
 box(X,Y,10.612,.26,.044,.021,'b6d7db')
for X in [3,16]:lamp(X,30.68,10.42)

def rope(x):return 22.84-1.59*sin(pi*(x+13)/14)**2
for k in [-1,1]:
 X=1+14*k
 cyl(X,38.2,22.94,1.254,.114,slate,n=48)
 cyl(X,38.2,23.231,1.438,.159,snow,n=48)
 line([(X+k*1.27*sin(a),38.2-1.27*cos(a),22.84) for a in np.linspace(0,pi,51)],.043,dark)
for X in [-13,1,15]:
 cyl(X,38.2,floor(X,38.2)-1,.163,23.56-floor(X,38.2),slate)
 box(X,38.2,23.12,.47,3.27,.225,slate)
 for k in [-1,1]:tube((X,38.2,21.47),(X,38.2+k*.91,23.09),.066,slate)
for side in [-1,1]:
 Y=38.2+side*1.27
 line([(x,Y,rope(x)) for x in np.linspace(-13,15,161)],.043,dark)
 for i in range(3):
  def gondola(t):
   L=1.27*pi;u=(t+(i+(3 if side>0 else 0))/6)*(56+2*L)%(56+2*L)
   if u<28:x=-13+u;y=36.93;a=0
   elif u<28+L:a=(u-28)/1.27;x=15+1.27*sin(a);y=38.2-1.27*cos(a)
   elif u<56+L:x=15-(u-28-L);y=39.47;a=pi
   else:a=pi+(u-56-L)/1.27;x=-13+1.27*sin(a);y=38.2-1.27*cos(a)
   return (x,y,rope(min(15,max(-13,x)))),(.023*sin(t*4*pi+i),0,a)
  with moving('索道缆车'+str((side+1)*2+i),(0,0,0),30,gondola):
   cyl(0,0,-.75,.044,.75,slate)
   box(0,0,-1.42,1.22,.926,.48,red)
   box(0,0,-.939,1.22,.924,.536,'496e7b');box(0,0,-.672,1.33,1.03,.137,snow)
   for a in [-1,0,1]:
    for b in [-1,1]:box(a*.58,b*.464,-.945,.04,.042,.51,wood)
   for b in [-1,1]:box(0,b*.473,-1.233,1.17,.024,.063,light)






flush('云山索道与两镇')
station(4)
frame(23.73,29.94,13.55,-.46,temple,0,0,0,9)
frame(26.82,36.17,16.8,-.46,temple,0,0,0,6.2)
# Two halls share their symmetry axis. Solid stone flight behind the lower hall.
for j in range(13):
 t=(j+.5)/13;dist=2.72+2.30*t
 X=23.73+dist*sin(.46);Y=29.94+dist*cos(.46)
 top=14.00+(17.25-14.00)*(j+1)/13
 box(X,Y,top-1.45,2.35,.203,2.90,rock,-.46)
 box(X,Y,top-.042,2.35,.207,.084,'a8b3bc',-.46)

for X,Y,z0,W,D in [(23,30,13.55,9.96,5.6),(26.82,36.17,16.8,7.18,4.3)]:
 box(X+.73*(X==23),Y,z0-2.46,W,D,4.95,rock,-.46 if X>0 else 0)
 for v in range(0 if X>0 else 6):
  box(X,Y-D/2-.035,z0-.58*v-.1,W+.05,.083,.074,slate)
for j in range(26):
 t=j/25;X=20.28+2.19*t;Y=22.98+4.41*t;Z=8.58+t*5.41
 box(X,Y,Z-1.10,3.32,.31,2.20,rock,-.46)
 box(X,Y,Z+.017,3.2,.315,.087,ice,-.46)
 for k in [-1,1]:
  A=X+1.55*k;B=Y-.77*k
  cyl(A,B,Z,.092,.38,slate)
  if j%5==0:cyl(A,B,Z,.119,.86,rock);cyl(A,B,Z+.86,.137,.22,light)
  if j<25:tube((A,B,Z+.69),(A+.0876,B+.1764,Z+.897),.052,white)
for i in range(169,179):
 a=P[i];b=P[i+1]
 for k in [-1,1]:
  r=a+k*norm[i]*1.88;s=b+k*norm[i+1]*1.88
  tube(r-[0,0,.2],s-[0,0,.2],.26,rock)
  tube(r+[0,0,.76],s+[0,0,.76],.09,ice)
  if i%3==0:tube(r,r+[0,0,.9],.11,rock)
  tube(r-[0,0,.38+((i-174)/6)**2],s-[0,0,.38+((i-173)/6)**2],.14,rock)
flush('山门石桥与模式口')
station(5)
box(35,-7,2.6,10,7,.48,rock);box(35,-7,7.18,10.2,7.24,.4,snow)
for X in [31.3,33.8,36.3,38.8]:
 for Y in [-9.4,-7,-4.6]:
  cyl(X,Y,2.69,.135,3.12,white);cyl(X,Y,5.79,.135,1.23,white,1.58,12)
for k in [-1,1]:
 for j in range(12):box(35+k*4.78,-10.21+.58*j,4.1,.25,.38,2.6,'976844')
for i in range(6):box(35+i*.5,-7,2.98+i*.35,8-i,3,.4,'b57e4b')
for i in range(21):
 for Y in [-10.5,-3.5]:cyl(30+i*.5,Y,2.7,.043,4.42,slate)
for i in range(1,14):
 for X in [30,40]:cyl(X,-10.5+i*.5,2.7,.042,4.42,slate)
for i in range(3):
 Z=3+i*1.89
 for k in [-1,1]:
  box(35,-7+3.458*k,Z,9.99,.062,.055,gold)
  box(35+4.935*k,-7,Z,.069,6.923,.056,gold)
for y0 in [-10.47,-3.53]:box(35,y0,4.87,9.96,.021,4.22,'86bbba')
box(39.98,-7,4.87,.02,6.91,4.22,'86bbba')
for y0 in [-9.19,-4.81]:box(30.02,y0,4.87,.025,2.54,4.22,'86bbba')
box(30.02,-7,6.26,.025,1.79,1.43,'86bbba')
for a in [-1,1]:
 Y=-7+a*.435
 box(29.93,Y,4.10,.072,.833,2.62,'5a9da8')
 box(29.84,Y+a*.405,4.10,.14,.063,2.69,'8f7246')
 box(29.84,Y,5.421,.14,.86,.061,gold)
 box(29.84,Y,2.782,.14,.86,.061,gold)
 tube((29.79,-7+a*.119,3.82),(29.79,-7+a*.119,4.25),.033,gold,n=12)
box(29.89,-7,5.47,.20,1.91,.10,gold)
box(29.89,-7,2.75,.20,1.91,.10,gold)
box(29.78,-7,2.76,.45,2.07,.20,rock)
for ix in range(4):
 for iy in range(3):
  X=31.3+ix*2.5;Y=-9.4+iy*2.4
  for k in range(16):
   a=k*pi/8
   tube((X,Y,5.65),(X+1.42*cos(a),Y+1.42*sin(a),6.95),.031,'ac7a48')
  cyl(X,Y,5.62,.161,.109,light)
  if iy==0:
   box(X,-9.98,3.5,1.89,.25,1.36,wood)
   for j in range(13):
    for row in range(3):
     box(X+(j-6)*.131,-10.12,3.07+row*.41,.097,.081,.304,['bf8660',white,red,green,'845441'][int(j*7+row*3+ix)%5])
   box(X,-10.14,4.18,1.92,.08,.047,light)
  orb(X,Y,7.38,.84,.81,.147,'b4cde0',24,8)
  orb(X,Y,7.42,.66,.63,.154,'799eb7',24,8)

for v,f in geo.values():
 v[:]=[(a+2.65,b,c) for a,b,c in v]
flush('银杏柱廊')
# Paired bronze hulls separated by a glazed water street
for i in range(2):
 X=45.59+4.52*i
 box(X,-6.92,2.147,4.25,6.85,1.15,rock)
 box(X,-6.92,4.31,4.11,6.71,3.29,'704637')
 for side in [-1,1]:
  for j in range(14):
   x0=X-1.944+.299*j;Y=-6.92+side*3.39
   box(x0,Y,4.36,.219,.071,2.83,'9d6853' if j%4 else light)
   box(x0,Y+.052*side,4.51,.064,.14,3.13,'cf9763')
  for j in range(19):box(X+side*2.082,-10.14+j*.354,4.24,.071,.145,2.98,'b47e4e')
 for k in range(3):
  box(X,-6.92,5.72+.17*k,4.23+.055*k,6.94+.052*k,.129,'bd8d65')
 for k in range(2):
  def sailroof(u,v):
   return (X-2.16+2.16*(k+u),-10.52+7.2*v,6.17+.22*cos(v*pi*2)+(.79+.58*(i==0))*u**1.7*(.54+.46*sin(v*pi)))
  for j in range(24):
   a=j/24;b=(j+1)/24
   for m in range(8):
    u=m/8;w=(m+1)/8
    mesh('e8eff8',[sailroof(u,a),sailroof(w,a),sailroof(w,b),sailroof(u,b)],[(0,1,2,3)])
   for v0 in [0,1]:tube(sailroof(v0,a),sailroof(v0,b),.047,gold)
   mesh('86bbba',[sailroof(1,a),sailroof(1,b),(X+2.16*k,-10.52+7.2*b,6.05),(X+2.16*k,-10.52+7.2*a,6.05)],[(0,1,2,3)])
  for v0 in [0,1]:
   for m in range(8):
    a=sailroof(m/8,v0);b=sailroof((m+1)/8,v0)
    mesh('aa8763',[a,b,(b[0],b[1],6.06),(a[0],a[1],6.06)],[(0,1,2,3)])
    tube(a,b,.046,white)
 for j in range(5):box(X,-10.48-.25*j,2.68-j*.118,4.17,.27,.167,'b49a88')
box(47.85,-7,4.25,.43,6.38,3.97,glass)
box(47.85,-7,6.27,.44,6.42,.094,light)
flush('银杏柱廊与运河粮仓')
station(6)
for i,c in enumerate(['d8bc8a','b65745','eacfb4','779998','d2996a','a65e57']):
 X=7.5+i*3.75;Y=-22.23+.007*(X-15)**2
 house(X,Y,1.75,3.38,4,(H:=4.13+.22*sin(i*1.2)+.08*rr(-1,1)),c,1)
 for k in [-1,1]:
  yy=Y+k*2.15
  for u in [-1,1]:
   tube((X,yy,H+3.17),(X+u*1.78,yy,H+1.78),.058,white)
   box(X+u*1.39,yy,2.94,.1,.126,2.3,white)
  box(X,yy,4.02,3.39,.19,.124,white)
  if i in (0,2,4):
   for j in range(4):
    box(X,yy,H+1.88+.37*j,3.27-j*.82,.14,.364,c)
    box(X,yy,H+2.052+.37*j,3.31-j*.82,.179,.09,snow)
   box(X,yy+.08*k,H+2.47,.38,.09,.6,light)
  else:
   box(X,yy+.11*k,H+2.1,.59,.098,.67,dark)
   box(X,yy+.185*k,H+2.1,.433,.083,.524,light)
  for j in range(11):
   box(X+(j-5)*.288,yy+.26*k,3.45,.283,.67,.085,[red,green,'976844'][i%3] if j%2 else white,0,k*-.39)
  festoon((X-1.56,yy+.56*k,3.38),(X+1.56,yy+.56*k,3.38),.157,13)
 chimney(X+.75,Y+.72,H+1.85,.42,.58,1.49,'89543e',1.24)
box(16,-25.3,.64,19.7,2,2.1,rock);box(16,-25.3,1.77,20,2.3,.2,snow)
cyl(4.44,-24,1.35,1.12,5.55,white,.69,16);cyl(4.44,-24,6.9,.96,1.22,light);cyl(4.44,-24,8.12,1.18,1.42,red,0)
for i in range(16):
 a=i*pi/8;X=4.44+1.17*cos(a);Y=-24+1.17*sin(a)
 cyl(X,Y,6.73,.036,.63,slate)
 if i%2==0:cyl(4.44+.947*cos(a),-24+.947*sin(a),6.91,.042,1.19,wood)
for h0 in [7.35,7.08]:line([(4.44+1.17*cos(a),-24+1.17*sin(a),h0) for a in np.linspace(0,2*pi,41)],.035,slate)
cyl(4.44,-24,6.67,1.27,.183,slate,n=32)
for j in range(3):
 cyl(4.44,-24,3.34+j,1.01-.077*j,.41,red,.975-.077*j,24)
cyl(4.44,-24,9.46,.055,.64,gold)
orb(4.44,-24,10.11,.093,.093,.093,light)
for X in [9,15,21]:
 box(X,-29.72,.53,1.25,6.56,.36,wood)
 for k in [-1,1]:
  cyl(X+k*.58,-32,0,.1,1.23,dark)
 # Moored launch hulls built below, not rectangular placeholders.
flush('彩色码头与泊船')
station(7)
house(-20,-28.4,1.55,3.85,3.1,2.65,'aac0bd',1)
for i in range(36):
 box(-6,-23.78-i*.325,1.995,2.37,.298,.19,wood)
for i in range(22):box(-10+i*.322,-34.61,1.994,.31,1.61,.19,wood)
for X in [-8,-4]:box(X,-30,3.61,.18,.3,3.25,white)
box(-6,-30,5.19,4.2,.3,.2,white);box(-6,-30,2.16,4.2,.3,.2,white)
wheel=(-11.8,-28.15,7.82)
for k in [-1,1]:
 for u in [-1,1]:
  tube((-11.8+u*2.21,-28.15+k*1.88,1.52),(-11.8,-28.15+k*1.03,7.82),.137,white)
tube((-11.8,-29.38,7.82),(-11.8,-26.92,7.82),.27,gold,n=24)
with moving('摩天轮轮架',wheel,30,lambda t:(wheel,(0,-2*pi*t,0))):
 for Y in [-28.77,-27.53]:
  for radius in [4.65,4.33]:line([(-11.8+radius*cos(t),Y,7.82+radius*sin(t)) for t in np.linspace(0,2*pi,97)],.074,white,8)
  for j in range(72):
   a=j*pi/36;X=-11.8+4.65*cos(a);Z=7.82+4.65*sin(a)
   orb(X,Y,Z,.078,.078,.078,light,6,4)
   if j%6==0:
    tube((-11.8,Y,7.82),(X,Y,Z),.045,gold);tube((X,-28.77,Z),(X,-27.53,Z),.071,wood)
    tube((X,Y,Z),(-11.8+4.33*cos(a+pi/6),Y,7.82+4.33*sin(a+pi/6)),.034,white)
for j in range(12):
 def cab(t):
  a=2*pi*(t+j/12);return (-11.8+4.65*cos(a),-28.15,7.82+4.65*sin(a)),(0,.033*sin(3*a),0)
 with moving('摩天轮座舱%02d'%j,(0,0,0),30,cab):
  for k in [-1,1]:tube((0,0,0),(.34*k,0,-.24),.032,wood)
  box(0,0,-.78,.83,.774,.36,red if j%2 else 'bd6543')
  box(0,0,-.43,.79,.736,.366,light);box(0,0,-.236,.924,.857,.108,red)
  for k in [-1,1]:
   for u in [-1,1]:box(.38*k,.36*u,-.435,.055,.063,.42,wood)











for k in [-1,1]:
 for j in range(6):
  X=-6+1.13*k;Y=-30.5-j*.57;cyl(X,Y,1.3,.067,1.4,wood)
  if j%2==0:cyl(X,Y,2.71,.109,.17,light)
for j in range(18):
 X=-21.6+j*.73;Y=-22.93+.58*cos(j*2.7);fir(X,Y,floor(X,Y)-.08,rr(2.15,4.05))
for X,Y in [(-22,-31),(-24,-30.82),(-20,-32),(-18,-31.11),(-14.56,-32.33),(1,-28),(1,-30),(-2,-23),]:
 fir(X,Y,floor(X,Y)-.12,rr(2.7,4.8))
for X in [-16.36]:
 for i in range(3):
  Y=-34+i*.41;box(X,Y,1.92,2.15,.32,.12,wood)
 for k in [-1,1]:box(X+k*.76,-33.52,1.69,.15,1,.48,slate)
flush('林间摩天轮与海边相框')
station(8)
cyl(0,0,1.86,8,.42,ice,n=80)
for r0 in [5.5,7.6]:loop(0,0,2.287,r0,gold,.018,96)
frame(0,0,2.55,0,spruce,15.74,2612,True)
cyl(0,0,17.8,.071,.92,gold)
for i in range(10):
 def vertex(k):
  a=pi*k/5;r=1.24 if not k%2 else .535
  return (r*sin(a),0,19.11+r*cos(a))
 a=vertex(i);b=vertex(i+1)
 for k in [-1,1]:mesh(light if i%2 else gold,[a,b,(0,.32*k,19.11)],[(0,1,2) if k==1 else (0,2,1)])
 tube(a,b,.038,light)
for i,(X,Y,w,H,c) in enumerate([(-3.31,-3.8,1.14,1.14,green),(-1.85,-4.37,1.27,.92,red),(-.18,-4.7,1.46,1.32,'a92024'),(1.44,-4.29,1.14,.86,'294938'),(2.83,-3.67,.89,1.23,red),(-3.98,-2.51,.96,.72,'b78345')]):
 Z=2.265;C=gold if i!=5 else red
 box(X,Y,Z+H*.5,w,w,H,c);box(X,Y,Z+H,w+.066,w+.066,.165,c)
 for k in [-1,1]:
  box(X,Y+k*(w*.5+.012),Z+H*.45,.14,.034,H*.9,C)
  box(X+k*(w*.5+.012),Y,Z+H*.45,.034,.14,H*.9,C)
  line([(X+k*w*.176*(1-cos(t)),Y+.09*sin(t),Z+H+.13+.084*(1-cos(t))+.088*sin(t)) for t in np.linspace(0,2*pi,18)],.046,C)
 box(X,Y,Z+H+.09,.144,w+.084,.028,C);box(X,Y,Z+H+.092,w+.079,.14,.029,C)
 orb(X,Y,Z+H+.143,.1,.106,.093,C,10,6)
flush('星树广场')
group('20 · 围炉市集与滨水街屋')
palette=['8b4937','c58255','436460','ba785b','79504a','98624b','a45646']

for j,(X,Y,Z,A) in enumerate(bazaar):
 frame(X,Y,Z,A,booth,red if j%2 else green)
# lit swags over the perimeter
poles=[]
for a in [207,160,113,66,19,-28]:
 t=math.radians(a);X=8.25*cos(t);Y=8.25*sin(t);Z=max(2.15,floor(X,Y))
 plazaStreetSites.append((X,Y,Z));poles.append((X,Y,Z+3.56))
for a,b in zip(poles,poles[1:]):festoon(a,b,.52,13)
for i,a in enumerate([200,170,158,135,108,83,67,44,18,7,-12,-31,227]):
 t=math.radians(a);r=6.67+.37*cos(i*7);crowd(r*cos(t),r*sin(t),2.29,t+1.2,palette[(i+2)%7] if i%2 else red)
for X,Y in [(-6,-5.3),(6.3,-4.85),(-16,6.1),(12,-4.73),(-20,-7.5),(19,-11.25)]:
 lamp(X,Y,floor(X,Y)-.11)
# plaza bridge
for j in range(33):
 Y=6.84+j*.265;Z=2.3+j*.078+.52*sin(j*pi/32)
 box(0,Y,Z-.145,2.56,.262,.29,wood)
 for k in [-1,1]:
  if j%4==0:cyl(k*1.21,Y,Z-.24,.081,1.19,dark);cyl(k*1.21,Y,Z+.95,.085,.128,light)
  if j:
   for dz,c in [(-.16,dark),(.8,wood)]:tube((k*1.21,Y-.265,Zprev+dz),(k*1.21,Y,Z+dz),.074,c)
 Zprev=Z
flush('钟声广场 · 灯市')
group('21 · 沿坡市集')
# Short street fronts bent around the bend at a fixed setback.
def curvedshop(left,right,k,base,col):
 global geo
 parent=geo;geo=defaultdict(lambda:[[],[]])
 M=np.arange(left,right+1);pts=P[M]+k*norm[M]*4.32
 w=sum(np.linalg.norm(b[:2]-a[:2]) for a,b in zip(pts,pts[1:]))-.08
 if k==-1:w=2.34
 shop(w,col)
 for x0 in [-.22*w,.22*w]:
  box(x0,1.3,1.32,w*.28,.1,1.27,dark)
  box(x0,1.366,1.32,w*.24,.046,1.12,light)
  box(x0,1.4,1.32,.066,.07,1.15,wood)
  box(x0,1.4,1.32,w*.3,.06,.074,wood)
  box(x0,1.41,.65,w*.32,.31,.1,snow)
 for x0 in [-.48*w,.48*w]:box(x0,1.33,.98,.098,.15,3,dark)
 box(0,1.28,-.82,w,.16,1.55,rock)
 for z0 in [-1.34,-.85,-.33,2.19]:box(0,1.365,z0,w,.1,.052,slate)
 box(0,0,-1.59,w,2.56,1.07,rock)
 for a in [-1,1]:
  box(a*w*.5,0,1.17,.102,.99,1.3,dark)
  box(a*(w*.5+.056),0,1.17,.04,.77,1.05,light)
  box(a*(w*.5+.08),0,1.17,.05,.048,1.09,wood)
 local=geo;geo=parent
 def warp(x,y,z):
  i=(left+right)*.5+k*x*(right-left)/(w+.12);j=int(i);t=i-j
  pos=(1-t)*(P[j]+k*(4.32+y)*norm[j])+t*(P[j+1]+k*(4.32+y)*norm[j+1])
  if k==-1:
   n=[184,193,203].index(int((left+right)/2))
   X,Y,a=[(21.89,14.57,2.56),(24.32,12.8,2.47),(26.46,10.44,2.16)][n]
   x*=2.34/w
   return (X+x*cos(a)-y*sin(a),Y+x*sin(a)+y*cos(a),base+z)
  return (pos[0],pos[1],base+z)
 for c,(vs,fs) in local.items():mesh(c,[warp(*v) for v in vs],fs)
for k,bounds in [(1,[182,190,198,205,212]),(-1,[179,189,198,209])]:
 for j,(l,r_) in enumerate(zip(bounds,bounds[1:])):
  i=(l+r_)//2;curvedshop(l,r_,k,P[i,2]-.073,palette[j+1])
  if j<2:
   B=P[i]+norm[i]*k*1.986;crowd(B[0],B[1],B[2]-.11,atan2(norm[i,1]*k,norm[i,0]*k)+pi/2,red if j else green)
flush('模式口 · 坡街铺面')

# Timber retaining wall, lanterns and individual stone courses along the high bank
group('22 · 石岸与临水步道')
for j in range(145):
 X=-19.8+j*.272;Y=river(X)+rw(X)+.68
 Z=4.95+.39*cos(.16*X)-.63*smooth((X-7)/9)
 if abs(X)<1.51:continue
 a=atan2(river(X+.15)-river(X-.15)+rw(X+.15)-rw(X-.15),.3)
 box(X,Y,(Z+level(X)-.45)/2,.355,1.52,Z-level(X)+.45,rock,a)
 box(X,Y+.217,Z+.048,.341,1.91,.139,wood,a)
 box(X,Y-.698,Z+.126,.344,.24,.178,ice,a)
 if j%5==0:
  cyl(X,Y-.67,Z,.068,.83,dark)
  if j%15==0:cyl(X,Y-.67,Z+.83,.101,.2,light)
 if abs(X)>1.78:
  U=X-.272;V=river(U)+rw(U)+.01
  tube((U,V,Z+.764),(X,Y-.67,Z+.764),.047,wood)
for j in range(8):
 X=-.875+1.75*(j%2);Y=15.29+.45*(j//2)
 box(X,Y,4.74+.18*(j//2),1.75,.46,.29,rock)
for X,Y in [(-31,7.5),(-24,7),(-19,8.1),(-10,8.4),(14,2.65),(10.5,11.5),(28.91,8.72),(39,9)]:
 if floor(X,Y)>.75:lamp(X,Y,floor(X,Y)-.24)
flush('滨水灯廊')
group('23 · 桦林与街角')
for X,Y,H in [(-37,10,5),(-35,11,6),(-45.6,13.17,3.2),(-33.7,12.5,4.7),(-44.9,5.95,3.6),(-43.4,6.7,3.12),(-18,-11,4.1),(-16,-10,3.75),(-21,-9.2,3.6),(-14,4.4,4.25),(-12.5,5.6,3.7),(-12.2,7,3.4),(-22,4,3.8),(-25,4.75,4.1),(-7.75,21.88,3.2),(1,20,4.55),(2.21,21,3.1),(14.8,17.44,3.4),(16.48,26.94,4.74),(16.9,29.63,3.66),(16.9,33.3,4.1),(26,23.6,5.3),(27.7,25.8,4.79),(30,26,4.96),(29.45,23.77,3.76),(13,-.85,4.21),(15,-2,3.5),(24,-4.5,4.12),(21,-4.77,3.64),(21.36,-6.75,3.1),(11.15,-12,3.6),(7.6,-11.6,3.25),(5.4,-12.3,2.7),(-26,-31,4.25),(-27.5,-32.11,3.24),(-22.8,-29,3.72),(-28.8,-20.6,3.2),(-31.4,-23.1,3.2),]:
 fir(X,Y,floor(X,Y)-.35,H)
def bench(X,Y,Z,A):
 seats.append((X,Y,Z,A))
 def parts():
  for k in [-1,1]:
   box(k*.83,0,.28,.09,.57,.58,dark);box(k*.83,.255,.66,.08,.1,1.03,dark)
  for i in range(3):box(0,(i-1)*.207,.555,2.13,.18,.087,wood)
  for i in range(2):box(0,.28,.84+i*.207,2.13,.13,.174,wood)
  box(0,.28,1.168,2.15,.16,.08,snow)
 frame(X,Y,Z,A,parts)
for X,Y,A in [(-17,-7.5,.05),(7.1,-6.36,-2.3),(-12.7,-6.3,1.02),(14.42,-11.56,.1),(31.17,-15.45,1.22),(-1,-26.6,-1.4)]:bench(X,Y,floor(X,Y)-.08,A)
for j,(X,Y) in enumerate([(-18.66,-7.22),(-17.85,-8.43),(-15.24,-8.13),(-14.65,-6.75),(-20.6,-6.86),(13.3,-10.54),(14.32,-10.64),(16.25,-11.6),(18.08,-11.43),(-8,-29.55),(-5.94,-32.5),(-6.6,-33.2),(-24.6,-28.9),(-25.3,-30.4),(-34.1,-30.2),(20,-25.3),(20.7,-25.33),(16.1,-25.58),(-3.64,-13.16),(-4.37,-13.17)]):
 Z=2.12 if j in (10,11) else 1.991 if 15<=j<=17 else floor(X,Y)
 crowd(X,Y,Z+.004,j*1.34,[red,green,'4a708a','a06d4a'][j%4])
flush('街角长椅')
group('24 · 林湾沙滩')
# Shoreline follows the height field, with sand that darkens at the waterline
for j in range(130):
 X=rr(-31,2);Y=shore(X)-rr(.82,1.72)
 if X**2+Y**2<53**2:_=rr(.16,.98)
flush('海滩与潮线')

group('25 · 橱窗与冬日小景')
# only nine nameplates; the smaller shops have ribbon, wreaths and winter greenery
def wreath(X,Y,Z,R):
 Q=[(X+R*cos(t),Y,Z+R*sin(t)) for t in np.linspace(0,pi*2,25)]
 line(Q,.072,green)
 for a,b,c in Q[::4]:cyl(a,b-.052,c,.043,.073,red)
 box(X,Y-.065,Z-R,.28,.09,.107,red)
def trim(W,D,H):
 wreath(0,-D/2-.215,H-.55,.246)
 for u in [-1,1]:
  for v in [u]:
   box(v*W*.299,D/2+.03,H*.49,.91,.145,1.29,dark)
   box(v*W*.299,D/2+.113,H*.49,.72,.045,1.11,light)
   box(v*W*.299,D/2+.152,H*.49,.045,.06,1.12,wood)
   box(v*W*.299,D/2+.153,H*.49,.75,.06,.045,wood)
  box(u*W*.41,D/2+.051,H*.5,.135,.106,H,wood)
flush("街巷灯景")
for j,(X,Y,Z,W,D,A,H) in enumerate(village):frame(X,Y,Z,A,lodge,j,W,D,H,palette[j%7])
flush("沿街小筑")
# Holiday carts in the square
def cart():
 for k in [-1,1]:
  Q=[(k*.59,.35*cos(t),.37+.35*sin(t)) for t in np.linspace(0,pi*2,19)];line(Q,.048,dark)
  for xyz in Q[::3]:tube((k*.59,0,.37),xyz,.022,wood)
  for v in [-1,1]:cyl(.51*k,.67*v,.4,.044,1.69,wood)
 box(0,0,.77,1.08,1.42,.54,red)
 for j in range(9):box(0,-.827+.206*j,2.03,1.49,.198,.14,white if j%2 else red)
 for j in range(3):
  for k in range(4):cyl(-.33+j*.32,-.54+.33*k,1.03,.129,.25,white if k%2 else gold,.095,8)
 festoon((.59,-.84,2),(.59,.84,2),.06,7)
for X,Y,A in [(-18,-12.55,-.35),(3.42,-13.68,-1.5),(27.6,-12.6,.85),(-27.7,-23.15,.3)]:
 frame(X,Y,floor(X,Y),A,cart)
for X,Y in [(-19,-13.3),(-16.95,-12.54),(3.25,-12.3),(4.15,-12.35),(26.9,-13.9),(-26.61,-23.17)]:crowd(X,Y,floor(X,Y),X,red if X<0 else green)
# Market street uses unified arches below.
for X,Y in [(-20,-19.83),(-15.66,-15.88),(2.46,-11.28),(7.7,-14.68),(26.5,-15.6),(-25.37,-29.11)]:
 lamp(X,Y,floor(X,Y)-.13)
for X in [9,15,21]:
 for j in range(10):box(X,-26.58-j*.665,.736,1.24,.642,.052,'976846' if j%2 else '855339')
 for j in [-1,1]:cyl(X+.55*j,-31.98,1.24,.123,.28,light)
for X in [-33.45,-30.1,-27]:
 fir(X,-22.1,floor(X,-22.1)-.18,rr(2.4,4.1))
flush('游摊 · 橱窗 · 船灯')

group('04 · 林带与街灯')
for i in range(6,len(P)-8,19):
 if i==6 or (15<P[i,0]<21 and 19<P[i,1]<25):continue
 X,Y,Z=P[i]+norm[i]*2.04
 if 26<X<42 and Y<-12:continue
 if min((X-u)**2+(Y-v)**2 for u,v,w in ring)<4.75:continue
 if (20<X<36 and Y>9) or (4<X<27 and Y<-16):continue
 if not(26<X<36 and -3<Y<10):lamp(X,Y,Z-.24)
occupied=[]
for i in range(1250):
 X,Y=rr(-53,53),rr(-31,53);R=math.hypot(X,Y)
 if -34<X<-11 and -19<Y<-10:continue
 if Y<-19 and -36<X<41:continue
 if 26<X<43 and Y<-12:continue
 if R<22 or (X<0 and -24<X<-4 and -14<Y<12):continue
 if 16<X<39 and 8<Y<33:continue
 if abs(Y-river(X))<rw(X)+1.46 or (abs(X)<17 and Y>28):continue
 if any((X-a)**2+(Y-b)**2<3.1 for a,b in occupied):continue
 if any(abs(X-a)<w*.5+1.68 and abs(Y-b)<d*.5+1.68 for a,b,_,w,d,_,_ in village):continue
 if (3<X<29 and Y<-15) or (-52<X<-31 and 2<Y<20) or (15<X<29 and 29<Y<40) or (21<X<26 and -8<Y<-1) or (-38<X<-26 and -27<Y<-18):continue
 if -28<X<-21 and 1<Y<10:continue
 if (41<X<53 and -13<Y<0) or (-39<X<-14 and 23<Y<39) or (abs(X)<18 and Y>31):continue
 if R>52.8 or R<10 or (Y<0 and abs(X)<5) or (abs(Y-5)<4 and X>12):continue
 if any(math.hypot(X-u,Y-v)<w+1 for u,v,_,w in sites+[(9,34,10,7),(-40,12,7,4),(-17,-24,1,6),(20,0,2,5),(27,17,6,7),(-28,29,1,7)]):continue
 if 29<X<45 and -12<Y<0:continue
 if 10<Y<18 and -27<X<-17:continue
 if ((P[:,0]-X)**2+(P[:,1]-Y)**2).min()<10:continue
 Z=floor(X,Y)
 if Z<1 or Z>18 or (R<33 and random.random()<.69):continue
 occupied.append((X,Y));fir(X,Y,Z-.38,rr(2.7,6.4) if R>33 else rr(1.8,3.7))
for j in range(5):
 X=-36+j*1.28;Y=-19.64;Z=floor(X,Y)
 if Z<.7:continue
 H=rr(2.6,4.8);fir(X,Y,Z-.31,H)
flush('雪松林')
group('31 · 山路灯火')
mountainLights=[]
for X,Y in [(-36,25),(-34,31),(-32,35),(-30,38),(-25,35.5),(-22,33.4),(-18,32.8),(-14,38.8),(-10,39.4),(-4,39.5),(2,40.0),(7,38.7),(12,39.3),(17,37.4)]:
 Z=floor(X,Y)
 # low lanterns with a post, cap, glowing glass and foundation; no disembodied points
 cyl(X,Y,Z-.3,.20,.40,rock,n=12);cyl(X,Y,Z+.08,.058,.92,dark,n=10)
 cyl(X,Y,Z+.95,.172,.29,light,.139,n=8);cyl(X,Y,Z+1.24,.21,.14,dark,.05,n=8)
 for k in range(4):
  A=k*pi/2;cyl(X+.136*cos(A),Y+.136*sin(A),Z+.96,.024,.30,dark,n=6)
 mountainLights.append([X,Y,Z+1.12])
flush('山路灯火')
group('07 · 门牌与送礼步道')
font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
font.pack()
def sign(name,x,y,z,a=0,w=3.25):
 u=sin(a);v=-cos(a)
 box(x,y,z,w,.15,.84,gold,a);box(x+u*.06,y+v*.06,z,w-.09,.16,.74,dark,a)
 f=bpy.data.curves.new(name,'FONT');f.body=name;f.font=font;f.align_x='CENTER';f.align_y='CENTER';f.size=.493;f.space_character=1.17;f.resolution_u=3;f.extrude=.012
 o=obj(name,f);o.location=(x+u*.156,y+v*.156,z);o.rotation_euler=(pi/2,0,a);f.materials.append(mat(light))
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 box(x-u*.075,y-v*.075,z,w-.09,.15,.74,dark,a)
 f=bpy.data.curves.new(name+' 背面','FONT');f.body=name;f.font=font;f.align_x='CENTER';f.align_y='CENTER';f.size=.493;f.space_character=1.17;f.resolution_u=3;f.extrude=.012
 o=obj(name+' 背面',f);o.location=(x-u*.163,y-v*.163,z);o.rotation_euler=(pi/2,0,a+pi);f.materials.append(mat(light))
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
old=geo;geo=humans;flush('行人');geo=old
doors=DOORS
giftPoints=[list(d) for d in doors]
for i in [3,5]:
 origin=Vector(P[K[i]*18]);d=Vector(doors[i]);v=origin-d;v.z=0;v.normalize();giftPoints[i]=list(d+v*.17)
signs=[(-24.12,-17.68,1.54),(-31.28,-1.94,1.571),(-24.21,18.57,.68),(-9.26,29.14,0),(17.47,24.1,-.46),(31.93,-5.14,-1.57),(21.07,-18.92,pi),(-4.14,-23.21,.41),(3.75,-5.19,.42)]
for j,(X,Y,A) in enumerate(signs):
 Z=max(floor(X,Y),doors[j][2]-.16)+1.65
 sign(names[j],X,Y,Z,A,2.48)
 for u in [-1.02,1.02]:
  a=X+u*cos(A);b=Y+u*sin(A);bottom=min(floor(a,b)-.38,Z-2.16)
  cyl(a,b,bottom,.079,Z-bottom+.44,wood)
  cyl(a,b,Z+.421,.09,.16,gold);orb(a,b,Z+.63,.095,.095,.118,light)
 box(X,Y,Z+.447,2.6,.26,.108,snow,A)
# Road grade samples from the two centerline polylines. Interpolate segment height instead of assuming a flat lane.
def roadGrade(x,y):
 p=np.array([x,y]);best=(1e9,0.)
 for line0,lift in [(P,.08),(ring,.101)]:
  a=line0[:-1,:2];delta=line0[1:,:2]-a
  t=np.clip(np.sum((p-a)*delta,axis=1)/np.maximum(1e-9,np.sum(delta*delta,axis=1)),0,1)
  ds=np.linalg.norm(p-a-t[:,None]*delta,axis=1);n=int(np.argmin(ds))
  if ds[n]<best[0]:best=(float(ds[n]),float(line0[n,2]+(line0[n+1,2]-line0[n,2])*t[n]+lift))
 return best
entryProfiles=[]
for j,(X,Y,Z) in enumerate(doors):
 end=Vector((X,Y,Z));start=Vector(P[K[j]*18]);start.z+=.081
 obj('礼物 · '+names[j],None).location=Vector(giftPoints[j])
 direction=end-start;direction.z=0;length=direction.length;direction.normalize()
 tang=Vector((-direction.y,direction.x,0))
 c=['9d7754','adbaad','bd8766','a6afba','a9b4bf','bba78c','ad8760','9d7754','b78553'][j]
 side=['806349','7b8986','956447','7d8695','788899','9e8c75','90704f','806349','9d7754'][j]
 W=1.65 if j in (0,7) else 1.50
 if j==0:
  # MOWU entrance is a single axis-aligned porch/stair assembly, with a full-width landing tight against the door.
  X0=-24.76;Y0=-15.02;half=.91
  axis=[(X0,2.320),(-23.62,2.320),(-23.62,2.247),(-23.22,2.247),(-23.22,2.108),(-22.81,2.108)]
  bottom=1.73
  for (x0,z0),(x1,z1) in zip(axis,axis[1:]):
   mesh(c,[(x0,Y0-half,z0),(x1,Y0-half,z1),(x1,Y0+half,z1),(x0,Y0+half,z0)],[(0,1,2,3)])
   if x1>x0:
    for k in [-1,1]:mesh(side,[(x0,Y0+k*half,z0),(x1,Y0+k*half,z1),(x1,Y0+k*half,bottom),(x0,Y0+k*half,bottom)],[(0,1,2,3)])
  x,z=axis[-1];mesh(side,[(x,Y0-half,z),(x,Y0+half,z),(x,Y0+half,bottom),(x,Y0-half,bottom)],[(0,1,2,3)])
  entryProfiles.append([[0.,2.108],[1.30,2.108],[1.8,2.247],[2.18,2.320],[length,2.320]])
  continue
 # Find where the footpath reaches the actual road shoulder, so it cannot start above a disconnected patch.
 edge=min(length*.84,1.65)
 for d0 in np.linspace(.4,max(.41,length*.86),32):
  pt=start+direction*d0
  if roadGrade(pt.x,pt.y)[0]>=1.60:edge=float(d0);break
 front=max(.36,edge-.22)
 center=start+direction*edge
 zRoad=roadGrade(center.x,center.y)[1]
 rampZ=zRoad+.012
 N=max(1,min(8,math.ceil(abs(Z-rampZ)/.105)))
 step=(length-edge)/N
 profile=[(front,rampZ),(edge,rampZ)]
 for i in range(N):
  d0=edge+i*step;d1=edge+(i+1)*step;top=rampZ+(Z-rampZ)*(i+1)/N
  profile.extend([(d0,top),(d1,top)])
 threshold=Vector(THRESHOLDS[j]);threshold.z=Z
 base=min(start.z,Z,rampZ)-.75
 # Make the first section match the road cross-slope. All subsequent treads and risers share exact edges.
 sections=[]
 for n,(d,z) in enumerate(profile):
  center=start+direction*d;center.z=z
  ends=[]
  for sideSign in [-1,1]:
   q=center+tang*sideSign*W/2
   if n==0:q.z=roadGrade(q.x,q.y)[1]+.012
   ends.append(tuple(q))
  sections.append(ends)
 sections.append([tuple(threshold+tang*k*W/2) for k in [-1,1]])
 # Solid continuous top (treads and vertical risers), no separated boxes.
 for A,B in zip(sections,sections[1:]):
  if max(Vector(A[0]).__sub__(Vector(B[0])).length,Vector(A[1]).__sub__(Vector(B[1])).length)<.0001:continue
  mesh(c,A+B[::-1],[(0,1,2,3)])
 # Side profile is one closed panel for each side, not mismatched dark riser cubes.
 for k in [0,1]:
  V=[v[k] for v in sections]
  V.extend([(V[-1][0],V[-1][1],base),(V[0][0],V[0][1],base)])
  mesh(side,V,[tuple(range(len(V))) if k==0 else tuple(reversed(range(len(V))))])
 for A in [sections[0],sections[-1]]:
  mesh(side,[A[0],A[1],(A[1][0],A[1][1],base),(A[0][0],A[0][1],base)],[(0,1,2,3)])
 A=sections[0];B=sections[-1];mesh(side,[(A[0][0],A[0][1],base),(A[1][0],A[1][1],base),(B[1][0],B[1][1],base),(B[0][0],B[0][1],base)],[(0,1,2,3)])
 entryProfiles.append([[float(d),float(z)] for d,z in profile])
flush('步道与铜框门牌')
group('32 · 圣诞松枝与丝带')
for i,(X,Y,A) in enumerate(signs):
 Z=max(floor(X,Y),doors[i][2]-.16)+1.65
 # Small evergreen decoration under the plaque, with subtle red bow and physical bulbs. Leave letters unobstructed.
 cx=X;cy=Y;zz=Z-.57;u=sin(A);v=-cos(A)
 pts=[(cx+.30*cos(q)*cos(A)+u*.12,cy+.30*cos(q)*sin(A)+v*.12,zz+.30*sin(q)) for q in np.linspace(0,2*pi,33)]
 line(pts,.050,'335d46',8)
 for n in range(0,32,5):
  x,y,z=pts[n];orb(x+u*.04,y+v*.04,z,.045,.043,.047,red if n%2 else gold,10,6)
 x=cx+u*.17;y=cy+v*.17
 for k in [-1,1]:orb(x+k*.11*cos(A),y+k*.11*sin(A),zz-.29,.122,.052,.057,red,14,8)
 orb(x,y,zz-.29,.045,.043,.049,gold,10,6)
flush('松枝花环')
group('26 · 东港与礁岸')
# Undulating aluminium sunshade around a glowing glazed auditorium
def shell(t,v):
 a=5.19+.31*sin(t*3+1)+.38*cos(t*4)
 r=(.81+.21*sin(v*2.76))*(1-.11*v)
 return (34+a*r*cos(t),-21.84+3.67*r*sin(t),2.14+v*(3.5+1.09*cos(3*t+.55)+.43*sin(5*t)))
box(34,-21.84,1.71,11.2,8.33,1.01,'798699')
for j in range(4):
 box(34,-26.15-.21*j,2.13-j*.14,7.8,.32,.19,ice)
for i in range(104):
 a,b=i*pi/52,(i+1)*pi/52
 p=shell(a,.078);q=shell(b,.078);g=shell(a,.81);h1=shell(b,.81)
 mesh(glass,[p,q,h1,g],[(0,1,2,3)])
 tube(p,g,.055,slate)
 if i%3:tube(p,shell(a,.25),.071,light)
 row=[shell(a,t) for t in np.linspace(.26+.21*(1+cos(3*a)),1,8)]
 line(row,.071,'adbccc')
 top=shell(a,1);end=shell(b,1)
 tube(top,end,.112,snow)
 mesh('c7d5e2',[top,end,(34,-21.84,6.94)],[(0,1,2)])
 if i%4==0:tube(top,(34,-21.84,6.98),.061,white)
FX,FY,FZ=34.0,-30.65,1.78
# Circular stone quay extending into the bay, connected to existing seafront stairs.
cyl(FX,FY,-.46,3.83,2.12,'536578',3.83,n=96)
cyl(FX,FY,1.62,3.86,.17,'c2c0b7',3.86,n=96)
box(FX,-27.20,1.56,3.58,2.05,.43,'87929d')
box(FX,-27.20,1.79,3.55,2.05,.07,'c5c2b7')
for j in range(32):
 t=j*2*pi/32;X=FX+3.74*cos(t);Y=FY+3.74*sin(t)
 if Y>FY+3.03 and abs(X-FX)<1.95:continue
 cyl(X,Y,FZ,.078,.62,slate,n=10);orb(X,Y,FZ+.63,.095,.095,.081,gold,12,8)
 t2=(j+1)*2*pi/32;xx=FX+3.74*cos(t2);yy=FY+3.74*sin(t2)
 if not(yy>FY+3.03 and abs(xx-FX)<1.95):tube((X,Y,FZ+.55),(xx,yy,FZ+.55),.048,slate,n=10)
# Paved radial promenade, water-filled sculptural basin, unobstructed jets.
cyl(FX,FY,FZ,2.25,.58,'8495a2',2.25,n=96)
cyl(FX,FY,FZ+.586,1.90,.041,'5a9da8',1.90,n=80)
for r in [2.16,1.94,1.52,1.12,.70]:
 loop(FX,FY,FZ+.63,r,'a58d65',.045,80)
for i in range(16):
 a=i*2*pi/16;x1=FX+1.53*cos(a);y1=FY+1.53*sin(a)
 line([(x1+(FX-x1)*t*.81,y1+(FY-y1)*t*.81,FZ+.66+4*t*(1-t)*(.62+.48*sin(a*3)**2)) for t in np.linspace(0,1,24)],.019,'8ecdff')
 orb(x1,y1,FZ+.65,.055,.055,.045,light)
for j in range(3):
 A=j*2*pi/3;X=FX+3.06*cos(A);Y=FY+3.06*sin(A)
 # Low bronze seat and a grounded plinth, distinct from street lamps.
 box(X,Y,FZ+.15,.87,.44,.25,'7b6d60',A)
 box(X,Y,FZ+.32,.98,.49,.095,'b48c5f',A)
fountainSite=[FX,FY,FZ+.65]
flush('东港 · 银色风帆')
def boulder(x,y,z,r):
 # fractured granite, wet at the foot and snow patches on the shoulder
 N=9;band=[]
 for j,(q,h0) in enumerate([(1.05,-.44),(1,.09),(.77,.58),(.41,.76)]):
  ring=[]
  for k in range(N):
   a=(k+.12*j)*2*pi/N;l=q*r*rr(.86,1.14)
   ring.append((x+l*cos(a),y+.81*l*sin(a),z+r*(h0+rr(-.077,.077))))
  if j:
   for i in range(N):
    mesh(('354458','59687a','8b96a2')[j-1],[band[i-1],band[i],ring[i],ring[i-1]],[(0,1,2,3)])
  band=ring
 mesh(snow if r>1 else '8090a3',band,[tuple(range(N))])
for i in range(34):
 X=27.6+10.8*i/33;Y=shore(X)+rr(-1.82,1.02)
 if X*X+Y*Y<51.4**2:
  if math.hypot(X-FX,Y-FY)>4.15:boulder(X,Y,max(.21,floor(X,Y)),rr(.54,1.69))
  else:
   old_geo=geo;geo=defaultdict(lambda:[[],[]]);boulder(X,Y,max(.21,floor(X,Y)),rr(.54,1.69));geo=old_geo
for i in range(18):
 X=26.5+rr(-.34,.95);Y=-26.97-i*.36;boulder(X,Y,max(.06,floor(X,Y)),rr(.38,.97))
for j in range(12):
 X=4.32+rr(-.32,.26);Y=-28-j*.84;boulder(X,Y,max(.07,floor(X,Y)),rr(.48,1.02))
for j in range(9):
 X=25+rr(-.5,1.22);Y=-36.58+rr(-1.2,1.28);boulder(X,Y,.12,rr(.55,1.25))
flush('礁岸 · 花岗岩')
group('29 · 山脊与风积雪')
# Irregular granite ledges and a continuous rolled snow lip
rng=random.Random(987)
def ledge(X,Y,Z,r):
 N=19;last=None;V=[];F=[]
 radii=[r*rng.uniform(.78,1.16) for _ in range(N)]
 heights=[rng.uniform(-.09,.12) for _ in range(N)]
 q=rng.uniform(.84,1.44);dx=rng.uniform(-.37,.37)
 for j,(rad,h0,col) in enumerate([(1.09,-1.35,rock),(1.08,-.39,rock),(.98,-.15,rock),(.91,.1,rock),(.83,.31,rock),(.73,.49,rock),(.6,.65,rock),(.43,.78,rock),(.22,.87,rock),(.006,.93,rock)]):
  band=[]
  for k in range(N):
   a=2*pi*k/N;R=radii[k]*rad*(1+.09*sin(j*.83+k*3.42))
   band.append((X+dx*r*h0+R*cos(a),Y+R*.84*sin(a)+r*h0*.32,Z+q*r*(h0+heights[k]*rad+.32*sin(a)*rad+.08*rad*cos(3*a+j))))
  if j:
   for k in range(N):
    lo=(j-1)*N;u=lo+k;v=lo+(k+1)%N;F.append((u,v,v+N,u+N))
  V.extend(band)
 mesh('646f7c',V,F)
for cx,cy,count,R in [(-40,22,26,1.47),(-37,30,22,1.1),(-30,38,23,1.5),(-21,37,24,1.63),(-16,41,24,1.39),(-8,44,23,1.18),(0,44,42,1.56),(9,44,25,1.36),(18,41,23,1.5),(26,40,24,1.12),(32,31,27,1.32),(39,24,32,1.43),(44,16,20,1.15),(-45,16,13,.96),(-36,12,14,.78),(35,10,23,.89)]:
 for _ in range(count):
  X=cx+rng.gauss(0,2.06);Y=cy+rng.gauss(0,1.64);r=R*rng.uniform(.34,1.13)
  if math.hypot(X,Y)+r*1.72>53.89 or (abs(X)<16.8 and Y<41.25) or (X<-17 and X>-37 and 24<Y<36.7):continue
  if min((X-u)**2+(Y-v)**2 for u,v,z,w in sites+[(22,35,17,4),(-40,14,12,4)])<(4.35+r)**2:continue
  if np.min((path[:,0]-X)**2+(path[:,1]-Y)**2)<(5.21+r)**2 or (X>26 and Y<23):continue
  Z=floor(X,Y)
  if math.hypot(X-24,Y-30)<6.15+r or math.hypot(X+37.15,Y-14.25)<2.5+r or math.hypot(X+43.2,Y-15.8)<4.4+r:continue
  if Z>9:ledge(X,Y,Z-.15*r,r)
flush('雪脊花岗岩')
group('27 · 冬海帆影')
def hull(L,B,c):
 rings=[]
 for q,z in [(.68,-.12),(.93,.21),(1,.69),(.985,.79)]:
  V=[]
  for k in range(36):
   a=pi*k/18;V.append((q*L*.5*cos(a),q*B*.52*sin(a)*(1-.34*cos(a)),z+.18*max(0,cos(a))**4))
  if rings:
   for j in range(36):mesh(white if z>.7 else c,[rings[j-1],rings[j],V[j],V[j-1]],[(0,1,2,3)])
  rings=V
 mesh('b0835b',rings,[tuple(range(36))])
def sailboat(L,c):
 hull(L,L*.31,'314960');H=L*1.12
 cyl(0,0,.7,.06,H+.3,white)
 for k in [-1,1]:
  for i in range(12):
   a=i/12;b=(i+1)/12
   def sail(t,u):
    return (.09*k+k*(1-t)*L*u*.404,.39*(1-t)*sin(u*pi),1.23+t*H*(.96 if k==1 else .72)+u*.1)
   for j in range(6):mesh(c if i in [3,4,9] and k==1 else 'f8efd9',[sail(a,j/6),sail(a,(j+1)/6),sail(b,(j+1)/6),sail(b,j/6)],[(0,1,2,3),(3,2,1,0)])
  tube((0,0,H+.95),(.45*k*L,0,.88),.021,wood)
  tube((0,0,1.18),(.44*k*L,0,1.18),.046,dark)
 cyl(0,0,H+1,.091,.164,light)
 for k in [-1,1]:
  for j in range(9):
   u=j/9;orb(k*u*.45*L,0,.94+H*(1-u),.034,.034,.039,light)
  tube((-.37*L,0,.88),(-.23*L,k*.099*L,1.12),.026,wood)
  for j in range(4):tube(((-.26+.14*j)*L,k*.124*L,.78),((-.26+.14*j)*L,k*.124*L,1.041),.02,white)
  tube((-.26*L,k*.124*L,1.04),(.16*L,k*.124*L,1.04),.022,white)
def fishing():
 hull(6.66,2.31,'1c577b')
 box(-.45,0,1.36,2.5,1.62,1.15,white);box(-.44,0,1.76,2.62,1.69,.48,glass)
 for j in range(5):box(-1.57+j*.56,0,1.76,.073,1.75,.55,white)
 box(-.43,0,2.08,2.99,1.99,.18,red);cyl(-.44,0,2.18,.068,1.52,white)
 tube((-.46,-.84,3.36),(-.46,.84,3.36),.044,wood)
 for k in [-1,1]:
  tube((-.44,.68*k,3.36),(2.6,.41*k,.98),.024,dark)
  for i in range(3):tube((-1.92+i*1.23,k*1.11,.7),(-1.92+i*1.23,k*1.18,.7),.226,dark)
  cyl(-.45,k*.77,2.18,.096,.17,light)
def launch(L,col):
 hull(L,L*.38,col)
 box(-.25,0,1.19,L*.45,L*.25,.84,white)
 box(-.25,0,1.55,L*.46,L*.257,.32,glass)
 for u in [-1,0,1]:box(-.25+u*L*.19,0,1.55,.055,L*.267,.36,white)
 box(-.25,0,1.77,L*.51,L*.30,.12,col)
 for side in [-1,1]:
  for j in range(5):
   X=L*(-.35+j*.16);Y=side*L*.15*sin(pi*(j+.7)/5.5)
   cyl(X,Y,.78,.027,.27,white,n=10)
  line([(L*(-.35+j*.16),side*L*.15*sin(pi*(j+.7)/5.5),1.05) for j in range(5)],.022,white)
  cyl(-.2,side*L*.135,1.82,.045,.11,red if side<0 else green,n=12)
 cyl(-.22,0,1.86,.028,.53,wood);orb(-.22,0,2.40,.055,.055,.055,light,12,8)
 for j in range(5):box(.64+j*.14,0,.81,.124,L*.19,.023,wood)
 # Real red-white life rings on port and starboard sides.
 for side in [-1,1]:
  yy=side*(L*.125+.055);xx=-.28;zz=1.20
  for k in range(8):
   a0=k*pi/4;b0=(k+1)*pi/4
   line([(xx+.235*cos(t),yy,zz+.235*sin(t)) for t in np.linspace(a0,b0,10)],.060,red if k%2==0 else 'f5ede1',10)
  for v in [-1,1]:tube((xx+v*.13,yy-side*.10,zz),(xx+v*.13,yy,zz),.019,'6e6a60',n=6)
 box(1.0,L*.145,.86,.17,.10,.065,slate);tube((.89,L*.145,.92),(1.11,L*.145,.92),.027,slate,n=8)

for j,X in enumerate([9,15,21]):
 frame(X+2,-33,.09,pi/2,launch,4.65,['8b393d','396578','376757'][j])
for j,(X,Y,A,L,C) in enumerate([(-15.63,-44.72,.31,5.5,'d08254'),(-4,-46,-.25,4.84,'639fc3'),(-24,-43,-.32,4.28,red)]):
 def sailpose(t):
  a=2*pi*t+j*2.1
  return (X+.66*sin(a),Y+.31*cos(a),.078+.062*sin(5*a)),(.049*sin(5*a),.025*cos(4*a),A+.11*sin(a))
 with moving('帆船%02d'%j,(0,0,0),[20,30,15][j],sailpose):sailboat(L,C)
def ship(t):
 a=2*pi*t;return (14.61+5.41*sin(a),-41.61-2.54*cos(a),.092+.062*sin(9*a)),(.044*sin(9*a),.028*cos(8*a),atan2(2.54*sin(a),5.41*cos(a)))
with moving('渔船归港',(0,0,0),60,ship):fishing()







for X,Y in [(5,-39),(24,-39),(1,-44)]:
 cyl(X,Y,.05,.412,.56,red,.29,16);cyl(X,Y,.59,.168,.78,white);cyl(X,Y,1.37,.158,.23,light)
for j in range(0):
 x0=15+rr(-4,4);y0=-42+rr(-1.02,.95);box(x0,y0,.033,rr(.22,.61),.057,.03,'4e8599')
flush('渔船 · 归航')

group('28 · 万平口金色沙滩')
# A heart in the white photo frame from the travel album
V=[(-6+.64*sin(t)**3,-30.04,4.25+.04*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))) for t in np.arange(48)*pi/24]
for j in range(48):
 mesh(red,[(-6,-30.04,4.34),V[j],V[j-1]],[(0,1,2),(2,1,0)])
line(V+[V[0]],.034,red)
# open timber pavilion and wedding arches
for j in range(5):
 x0=-22+.96*j
 for k in [-1,1]:
  cyl(x0,-34.25+k*1.06,1.51,.087,2.49,white)
  box(x0,-34.25+k*.55,4.29,.123,1.33,.14,white,0,-k*.58)
 for i in range(7):
  a=i*pi/6;Y=-34.25+cos(a);Z=3.72+.53*sin(a)
  cyl(x0,Y,Z,.145,.19,'edc2a9' if i%2 else white)
for i in [-1,1]:box(-20,-34.25+i*1.06,3.95,4.44,.14,.137,white)
for j in range(13):box(-22.62+.43*j,-34.25,1.628,.412,2.44,.126,'bf9271')
def lounger(X,Y,Z,A,col):
 def parts():
  for k in [-1,1]:
   # curved wooden rails, cross braces and paired legs
   line([(k*.44,-.91,.40),(k*.44,.05,.43),(k*.44,.43,.69),(k*.44,.88,1.10)],.055,'996640',10)
   for yy in [-.63,.39]:
    tube((k*.41,yy,.06),(k*.44,yy+.16,.43),.048,wood,n=10)
   tube((k*.4,-.72,.13),(k*.40,.50,.13),.042,wood,n=10)
  for yy,zz in [(-.91,.40),(.06,.43),(.88,1.10)]:tube((-.46,yy,zz),(.46,yy,zz),.045,wood,n=10)
  for j in range(9):
   x=-.405+j*.101;C=col if j%2==0 else 'f7e5c8'
   mesh(C,[(x,-.89,.43),(x+.102,-.89,.43),(x+.102,.08,.46),(x,.08,.46)],[(0,1,2,3),(3,2,1,0)])
   mesh(C,[(x,.08,.46),(x+.102,.08,.46),(x+.102,.86,1.13),(x,.86,1.13)],[(0,1,2,3),(3,2,1,0)])
  # bolster pillow and hinge hardware
  box(0,.67,.99,.65,.22,.12,'ede0c4',0,.65)
  for k in [-1,1]:orb(k*.46,.08,.45,.065,.051,.065,gold,12,8)
 frame(X,Y,Z,A,parts)
for j in range(3):
 X=-14.9+1.72*j;Y=-35.27;lounger(X,Y,floor(X,Y)+.075,.12*sin(j),['518d9a','b76452','5c7969'][j])
# driftwood swing
for X in [-2.22,1.06]:
 for k in [-1,1]:tube((X,-33+.86*k,1.5),(X,-33,4.78),.117,wood)
tube((-2.54,-33,4.71),(1.4,-33,4.71),.117,wood)
for X in [-1.43,.23]:tube((X,-33,2.2),(X,-33,4.71),.035,white)
box(-.6,-33,2.2,1.92,.62,.123,wood)
festoon((-2.52,-33,4.71),(1.39,-33,4.71),.31,12)
# Four distinct hand-sculpted sand mounds, with actual ground contact.
sand1='d5a368';sand2='e4b67c'
for j,(X,Y) in enumerate([(-14.5,-37.2),(-8,-37.1),(-25.5,-33.72),(-2,-36.4)]):
 Z=max(.06,floor(X,Y))
 if j==0:
  box(X,Y,Z+.26,1.26,.99,.52,sand1)
  for u in [-1,1]:
   for v in [-1,1]:
    cyl(X+.49*u,Y+.37*v,Z,.235,.75,sand2,.18,n=16)
    for a in range(5):
     t=a*2*pi/5;box(X+.49*u+.15*cos(t),Y+.37*v+.15*sin(t),Z+.78,.11,.10,.14,sand1,t)
  cyl(X,Y,Z+.52,.27,.36,sand2,.16,n=16)
  box(X,Y-.508,Z+.27,.30,.04,.40,'ad794c')
 elif j==1:
  for k in range(4):box(X,Y,Z+.13+k*.18,1.42-k*.26,1.19-k*.23,.27,sand1 if k%2 else sand2,.08)
  cyl(X,Y,Z+.91,.16,.16,sand2,.09,n=12)
 elif j==2:
  # heart-shaped sand relief
  pts=[]
  for k in range(48):
   t=k*2*pi/48;pts.append((X+.035*16*sin(t)**3,Y+.035*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)),Z+.12))
  v=[(X,Y,Z+.45)]+pts
  mesh(sand2,v,[(0,k+1,(k+1)%48+1) for k in range(48)])
  mesh(sand1,pts,[tuple(range(48))])
 else:
  cyl(X,Y,Z,.64,.14,sand1,.57,n=28)
  for k in range(5):orb(X+.32*cos(k*1.26),Y+.25*sin(k*1.26),Z+.16,.34,.29,.24,sand2,18,10)
  cyl(X,Y,Z+.12,.27,.79,sand2,.17,n=20);cyl(X,Y,Z+.91,.23,.20,sand1,.04,n=20)
 cyl(X,Y,Z+.79,.023,.43,wood,n=8);box(X+.139,Y,Z+1.15,.27,.027,.12,red)
for j in range(65):
 X=rr(-27,1);Y=shore(X)+rr(.93,1.81)
 if X<-19 and Y>-35.8:continue
 cyl(X,Y,1.55,.081,.04,white if j%3 else 'a27662',.036,6)
for k in [-1,1]:
 for j in range(6):
  X=-6+1.19*k;Y=-24.21-j*.96
  cyl(X,Y,1.5,.076,1.4,dark)
  if j<5:festoon((X,Y,2.86),(X,Y-.96,2.86),.12,3)

flush('金滩 · 林海婚廊')

group('29 · 林木实例')
for X,Y in [(-32,31),(-30.6,30),(-33.3,30),(-29.6,32),(-28.5,30.54),(-26.76,31.53),(-24.5,30.44),(-25.84,29.4),(-31.4,32.1),(-34.6,32),(-29,29.37),(-33,28.5),(-21,34.7),(-20.1,33.2),(-18.8,34.5),(-17.6,34.38),(-16.4,35),(-38.1,22),(-38.8,23),(-39.1,24.4),(-40,22.9),(16.42,31.3),(16.84,32.8),(17.21,34.1),(17.2,35.5),(18,37.5),(18,39),(16.7,39.3)]:
 fir(X,Y,floor(X,Y)-.66,2.53+.61*sin(X*3+Y))
# groves on the shoulders of the mountains
rgen=random.Random(788)
for x0,y0 in [(-41,20),(-37,28),(-32.6,38.8),(-26,39),(-18,42),(-12,43),(-7,42.7),(1,42.9),(6,43.2),(12,43.3),(18,41.7),(26,39),(31.4,33),(35,28),(41,20),(43,14),(-2,34),(1,36)]:
 for _ in range(7):
  X=x0+rgen.uniform(-2.4,2.4);Y=y0+rgen.uniform(-1.65,1.65)
  if math.hypot(X,Y)>52.72 or min(math.hypot(X-a,Y-b) for a,b,*_ in pinePts)<1.11:continue
  if Y<38 and X<3 and X>-14:continue
  Z=floor(X,Y)
  if Z<6:continue
  fir(X,Y,Z-.68,rgen.uniform(2.55,4.45))
placeforest()
group('33 · 星灯街巷')
streetLights=[];streetPosts=[];archCenters=[];scene=bpy.context.scene
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
def roadLampClear(x,y,z,height=3.4,r=.24):
 for dx,dy in [(0,0),(r,0),(-r,0),(0,r),(0,-r)]:
  p=Vector((x+dx,y+dy,z+.14))
  h=scene.ray_cast(deps,p,Vector((0,0,1)),distance=height)
  if h[0] and h[4].type=='MESH':return False
 return True
def streetSite(i,sg,offset):
 v=P[i]+norm[i]*sg*offset;x,y=v[:2];z=floor(x,y)
 if abs(z-P[i,2])>.85 or z<.7 or curbOpening(x,y):return None
 if min([math.hypot(x-u,y-v) for u,v in streetPosts]+[999])<2.4:return None
 if not roadLampClear(x,y,z,4.7,.31):return None
 return (float(x),float(y),float(z))
def festivePost(X,Y,Z,H=2.68):
 cyl(X,Y,Z-.13,.27,.28,rock,n=16)
 cyl(X,Y,Z+.10,.11,.35,'334153',.082,n=12)
 cyl(X,Y,Z+.43,.065,H-.62,'354148',.050,n=12)
 # Garland around a real cast-iron pole, with restrained red ribbon and tiny amber bulbs.
 Q=[]
 for n in range(46):
  t=n/45;A=t*6*pi
  Q.append((X+.093*cos(A),Y+.093*sin(A),Z+.49+t*(H-1.02)))
 line(Q,.041,'355843',8)
 for n in range(4,45,7):
  xx,yy,zz=Q[n];orb(xx,yy,zz,.047,.046,.047,light,9,6)
 for k in [-1,1]:orb(X+k*.11,Y-.087,Z+1.45,.13,.062,.063,red,12,8)
 orb(X,Y-.124,Z+1.45,.055,.045,.050,'c48c48',10,6)
 cyl(X,Y,Z+H-.28,.15,.29,light,.13,n=8)
 cyl(X,Y,Z+H+.01,.20,.13,'334153',.045,n=8)
 streetLights.append([X,Y,Z+H-.12]);streetPosts.append((X,Y))
def starOutline(cx,cy,cz,R,U,V):
 Q=[]
 for k in range(11):
  t=2*pi*k/10+pi/2;rr=R if k%2==0 else R*.44
  Q.append(tuple(Vector((cx,cy,cz))+U*(rr*cos(t))+V*(rr*sin(t))))
 line(Q,.035,light,8);line(Q,.017,gold,6)
# Try unobstructed scenic road sections, away from the Chinese halls, gifts and low bridges.
for i in [187,196,206,16,88,142,263,300,343,396]:
 if i in range(216,254):continue
 A=B=None
 for off in ([2.13,2.28,2.46,2.63] if i in [187,196,206] else [2.28,2.46,2.63]):
  A=streetSite(i,-1,off);B=streetSite(i,1,off)
  if A and B:break
 if not A or not B:continue
 ca=Vector(A);cb=Vector(B);v=Vector(P[i]);Z=v.z+4.80
 # The lowest part of the swag / central star remains above the tallest sleigh element with generous clearance.
 if max(Z-ca.z,Z-cb.z)>6.0:continue
 direct=(cb-ca);horizontal=Vector((direct.x,direct.y,0));length=horizontal.length;horizontal.normalize()
 blocked=False
 for dz in [-.85,-.48,0,.25]:
  q=Vector((ca.x,ca.y,Z+dz));h=scene.ray_cast(deps,q,horizontal,distance=length)
  if h[0]:blocked=True;break
 if blocked:continue
 # Two proper street standards and a lit evergreen swag; no disembodied light source.
 for q in [ca,cb]:
  festivePost(q.x,q.y,q.z,2.58)
  tube((q.x,q.y,q.z+2.72),(q.x,q.y,Z),.059,'354148',.046,10)
  cyl(q.x,q.y,Z,.126,.13,gold,.04,n=12)
 qa=Vector((ca.x,ca.y,Z));qb=Vector((cb.x,cb.y,Z))
 for layer in [0,1]:
  Q=[]
  for k in range(26):
   t=k/25;p=qa.lerp(qb,t);p.z-=.46*4*t*(1-t)+layer*.16
   Q.append(tuple(p))
  line(Q,.054 if layer==0 else .021,'365b40' if layer==0 else gold,8)
  for k,p in enumerate(Q[::2]):
   xx,yy,zz=p;orb(xx,yy,zz-.055,.051,.051,.056,light if layer==0 else 'e9ad56',9,6)
 m=qa.lerp(qb,.5);m.z-=.72
 starOutline(m.x,m.y,m.z,.54,horizontal,Vector((0,0,1)))
 for side in [-1,1]:
  q=qa.lerp(qb,.18 if side==-1 else .82);q.z-=.29
  for u in [-1,1]:
   r=q+horizontal*(u*.16);orb(r.x,r.y,r.z,.16,.073,.074,red,12,8)
  orb(q.x,q.y,q.z,.056,.055,.059,gold,10,6)
 archCenters.append([i,float(m.x),float(m.y),float(Z)])
# Square swags use matching standards.
for X,Y,Z in plazaStreetSites:
 festivePost(X,Y,Z,2.58)
 tube((X,Y,Z+2.72),(X,Y,Z+3.56),.059,'354148',.044,10)
 cyl(X,Y,Z+3.56,.126,.13,gold,.04,n=12)
# Alternate shoulders, no second redundant row.
for j,i in enumerate([9,38,64,112,125,160,230,247,280,320,367,384,405]):
 for sg in ([1,-1] if j%2 else [-1,1]):
  q=streetSite(i,sg,2.20)
  if q and min([math.hypot(q[0]-x,q[1]-y) for x,y in streetPosts]+[999])>=5.0:
   festivePost(*q,2.58);break
for x,y,oldz in legacyStreetSites:
 z=floor(x,y)
 if z<.55 or curbOpening(x,y) or abs(z-oldz)>.85:continue
 if min([math.hypot(x-u,y-v) for u,v in streetPosts]+[999])<5.6:continue
 if not roadLampClear(x,y,z,3.0,.29):continue
 festivePost(x,y,z,2.58)
ringD=np.gradient(ring,axis=0);ringNorm=np.stack([-ringD[:,1],ringD[:,0],0*ringD[:,0]],1);ringNorm/=np.linalg.norm(ringNorm,axis=1)[:,None]
for j,i in enumerate([20,49]):
 for sg in ([1,-1] if j else [-1,1]):
  x,y,_=ring[i]+ringNorm[i]*sg*2.12;z=floor(x,y)
  if z>.65 and abs(z-ring[i,2])<.75 and not curbOpening(x,y) and min([math.hypot(x-u,y-v) for u,v in streetPosts]+[999])>5.3 and roadLampClear(x,y,z,3.,.29):
   festivePost(x,y,z,2.58);break
print('UNIFIED_LAMPS',len(streetPosts),'ARCHES',[int(a[0]) for a in archCenters])
flush('星灯街巷')
# Small station-specific additions, only on verified empty ground.
group('34 · 旅行印记')
def freePatch(x,y,r,h):
 z=floor(x,y)
 if z<.5 or not roadLampClear(x,y,z,h,r):return None
 return z
# Taiwoo: a compact ski rack with visible, paired skis and poles, not a fictitious landmark.
for X,Y in [(-12.65,29.42),(-1.52,29.75)]:
 Z=freePatch(X,Y,.55,1.85)
 if Z is None:continue
 box(X,Y,Z+.10,1.20,.48,.20,wood)
 for k in [-1,1]:tube((X+k*.53,Y,Z+.21),(X+k*.53,Y,Z+1.20),.052,'6c4736',n=10)
 tube((X-.59,Y,Z+.98),(X+.59,Y,Z+.98),.052,wood,n=10)
 for j,col in enumerate(['b63a36','427f91','e6b767']):
  xx=X-.36+j*.36
  for side in [-1,1]:
   x=xx+side*.065;line([(x,Y-.17,Z+.18),(x,Y-.045,Z+1.12),(x,Y+.09,Z+1.49)],.049,col,8)
   box(x,Y-.055,Z+.65,.08,.095,.115,dark)
# Tongzhou: a sculptural open book on a low pedestal, alluding to the library and its reading experience.
for X,Y in [(34.1,-12.1),(40.0,-12.0)]:
 Z=freePatch(X,Y,.58,1.3)
 if Z is None:continue
 box(X,Y,Z+.18,1.08,.76,.36,'85939c')
 box(X,Y,Z+.40,.91,.63,.13,'ad9d7e')
 for k in [-1,1]:
  V=[(X,Y-.34,Z+.55),(X+k*.61,Y-.34,Z+.74),(X+k*.61,Y+.34,Z+.74),(X,Y+.34,Z+.55)]
  mesh('e6cf9e',V,[(0,1,2,3)])
  for j in range(4):
   y=Y-.24+j*.13;t=.20+.07*(j%2)
   tube((X+k*.10,y,Z+.59),(X+k*.49,y,Z+.70),.012,'a48556',n=6)
 tube((X,Y-.36,Z+.56),(X,Y+.36,Z+.56),.041,'a87e4e',n=10)
 break
# Botanical labels anchored into soil, facing the central aisle.
for j,labels in enumerate([['棕榈','热带植物'],['仙人掌','多肉植物'],['兰花','一品红']]):
 X=-37.38+(j-1)*3.84
 for k,name in enumerate(labels):
  yy=-2.00+3.15*k;sg=1 if k==0 else -1;xx=X+sg*.56;zz=4.49
  cyl(xx,yy,4.07,.034,.42,'44644c',n=8)
  box(xx,yy,zz,.055,.61,.24,'314d43')
  box(xx-sg*.033,yy,zz,.018,.565,.202,'f2e2bb')
  f=bpy.data.curves.new('PlantLabel '+str(j)+str(k),'FONT');f.body=name;f.font=font;f.align_x='CENTER';f.align_y='CENTER';f.size=.115;f.extrude=.002;f.resolution_u=2
  o=obj('PlantLabel '+str(j)+str(k),f);o.location=(xx-sg*.046,yy,zz);o.rotation_euler=(pi/2,0,-sg*pi/2);f.materials.append(mat('314d43'))
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
# Harbour cleats and rope coils attached to real dock posts.
for X in [9,15,21]:
 for k in [-1,1]:
  x=X+k*.36;y=-31.10
  box(x,y,.80,.19,.15,.09,'334153')
  tube((x,y-.11,.87),(x,y+.11,.87),.038,'334153',n=10)
 Q=[(X-.27+.23*cos(t)*(1-t/(10*pi)*.55),-30.80+.18*sin(t)*(1-t/(10*pi)*.55),.790+.002*t) for t in np.linspace(0,10*pi,100)]
 line(Q,.022,'a98a67',8)
 # Smooth sagging mooring line with a short wrap around the existing bollard.
 Q=[(X+.58-.10*cos(t),-32+.10*sin(t),1.145+.004*t) for t in np.linspace(-pi/2,5*pi/2,40)]
 line(Q,.035,'b2946c',10)
 Q=[(X+.58+.74*t,-32+.025*sin(pi*t),1.17*(1-t)+.92*t-.19*4*t*(1-t)) for t in np.linspace(0,1,27)]
 line(Q,.035,'b2946c',10)
 # Connected wooden stairs from the quay edge to the lower pier.
 # Existing quay top is at 1.87 and the pier planks at .76.
 for j in range(7):
  yy=-26.40-(j+.5)*.20;top=1.87-(j+1)*1.11/7
  hh=max(.08,top-.735)
  box(X,yy,.735+hh/2,1.21,.205,hh,'815a3c')
  box(X,yy,top-.025,1.23,.204,.07,'ad865a')
 for sg in [-1,1]:
  for j in [0,3,6]:
   yy=-26.4-(j+.5)*.20;top=1.87-(j+1)*1.11/7
   cyl(X+sg*.54,yy,top,.042,.49,'5f4435',n=10)
  tube((X+sg*.54,-26.5,1.87-1.11/7+.50),(X+sg*.54,-27.7,.76+.50),.044,'78583e',n=10)
  for yy in [-27.85,-29.55]:
   cyl(X+sg*.50,yy,-.04,.105,.49,'684a37',n=10)

# Reserve each decoration's full footprint, including seating, streets, gift paths and people.
decorSites=[]
# Candidate positions follow the roads but remain beyond the curb.
decorCandidates=[]
for path0 in [P,ring]:
 D0=np.gradient(path0,axis=0)
 NN0=np.stack([-D0[:,1],D0[:,0]],axis=1);NN0/=np.maximum(np.linalg.norm(NN0,axis=1)[:,None],.001)
 for ix in range(3,len(path0)-3,5):
  for sideSign in [-1,1]:
   for offset in [2.85,3.25,3.8,4.5]:
    q=path0[ix,:2]+sideSign*offset*NN0[ix];decorCandidates.append(tuple(map(float,q)))
def decorPatch(x,y,r,h):
 z=floor(x,y)
 if z<.70 or math.hypot(x,y)>50 or curbOpening(x,y):return None
 if roadGrade(x,y)[0]<1.83+r:return None
 if min([math.hypot(x-u,y-v) for u,v in streetPosts]+[999])<r+.72:return None
 if min([math.hypot(x-q[0],y-q[1]) for q in crowdPts]+[999])<r+.80:return None
 if min([math.hypot(x-q[0],y-q[1]) for q in giftPoints]+[999])<r+1.40:return None
 for bx,by,bz,ang in seats:
  dx=x-bx;dy=y-by;lx=dx*cos(ang)+dy*sin(ang);ly=-dx*sin(ang)+dy*cos(ang)
  if abs(lx)<1.13+r+.18 and abs(ly)<.38+r+.18:return None
 if any(math.hypot(x-q[0],y-q[1])<r+q[3]+.25 for q in decorSites):return None
 # Sample the disk, not only its center, to prevent edges of presents hitting benches, walls, trees.
 for rr0 in [0,r*.48,r*.88]:
  for a0 in ([0] if rr0==0 else np.linspace(0,2*pi,12,endpoint=False)):
   xx=x+rr0*cos(a0);yy=y+rr0*sin(a0);zz=floor(xx,yy)
   if abs(zz-z)>.30:return None
   h0=scene.ray_cast(deps,Vector((xx,yy,zz+.105)),Vector((0,0,1)),distance=h)
   if h0[0] and h0[4].type=='MESH':return None
 return z
def closestDecorRoad(x,y):
 p=np.array([x,y]);best=(1e9,None)
 for line0 in (P,ring):
  a=line0[:-1,:2];d=line0[1:,:2]-a
  t=np.clip(np.sum((p-a)*d,axis=1)/np.maximum(1e-9,np.sum(d*d,axis=1)),0,1)
  ds=np.linalg.norm(p-a-t[:,None]*d,axis=1);n=int(np.argmin(ds));q=line0[n]+(line0[n+1]-line0[n])*t[n]
  if ds[n]<best[0]:best=(float(ds[n]),q)
 return best

def clearDecorView(eye,target):
 eye=Vector(eye);target=Vector(target);delta=target-eye
 hit=scene.ray_cast(deps,eye,delta.normalized(),distance=max(.01,delta.length-.08))
 return not hit[0]

def chooseDecor(target,r,h,kind,maxDist=5.8,minSame=6.0,view=None):
 tx,ty=target;opts=[(tx,ty)]+sorted(decorCandidates,key=lambda q:(q[0]-tx)**2+(q[1]-ty)**2)
 reserved=kind in ('mailbox','nutcracker','snowfamily')
 possible=[]
 for x,y in opts:
  dist=math.hypot(x-tx,y-ty)
  if dist>maxDist:break
  if any(q[4]==kind and math.hypot(x-q[0],y-q[1])<minSame for q in decorSites):continue
  if reserved:
   if any(math.hypot(x-sx,y-sy)<2.35+r for sx,sy,_ in signs):continue
   rd,q=closestDecorRoad(x,y)
   if rd>4.15:continue
  z=decorPatch(x,y,r,h)
  if z is None:continue
  if reserved:
   # Check both lower and upper parts from scene camera AND curb; a fence or sign cannot hide the figure.
   if not all(clearDecorView((q[0],q[1],q[2]+2.1),(x,y,z+f*h)) for f in (.30,.72)):continue
   if view and not all(clearDecorView(view,(x,y,z+f*h)) for f in (.30,.72,.92)):continue
   possible.append((dist+.85*abs(rd-2.85),x,y,z))
   if len(possible)>=6:break
  else:
   decorSites.append([float(x),float(y),float(z),float(r),kind]);return x,y,z
 if possible:
  _,x,y,z=min(possible);decorSites.append([float(x),float(y),float(z),float(r),kind]);return x,y,z
 return None
def mailbox(X,Y,Z):
 oldcounts={c:len(v[0]) for c,v in geo.items()}
 cyl(X,Y,Z-.05,.31,.22,'58636b',n=20)
 cyl(X,Y,Z+.17,.115,.63,'4d4340',n=16)
 box(X,Y,Z+.92,.65,.52,.65,'a12930')
 orb(X,Y,Z+1.23,.345,.275,.20,'a12930',24,12)
 box(X,Y-.272,Z+1.08,.39,.035,.10,'4b2928')
 box(X,Y-.276,Z+.86,.45,.033,.22,'b98f57')
 box(X,Y-.300,Z+.86,.40,.016,.16,'f0d8aa')
 line([(X-.12,Y-.313,Z+.81),(X-.12,Y-.313,Z+.91),(X+.12,Y-.313,Z+.91),(X+.12,Y-.313,Z+.81),(X-.12,Y-.313,Z+.81)],.011,'8d3e34',6)
 line([(X-.12,Y-.313,Z+.91),(X,Y-.313,Z+.845),(X+.12,Y-.313,Z+.91)],.010,'8d3e34',6)
 # Front of letterbox faces the accessible road, rather than an inaccessible bank.
 _,q=closestDecorRoad(X,Y);A=atan2(q[1]-Y,q[0]-X)+pi/2
 for c,(verts,faces) in geo.items():
  for k in range(oldcounts.get(c,0),len(verts)):
   x,y,z=verts[k];dx=x-X;dy=y-Y;verts[k]=(X+dx*cos(A)-dy*sin(A),Y+dx*sin(A)+dy*cos(A),z)
def decorGift(X,Y,Z,c,A=0,S=1.0):
 w=.32*S;d=.28*S;h=.30*S
 box(X,Y,Z+h*.5,w,d,h,c,A);box(X,Y,Z+h+.019,w*1.09,d*1.08,.064*S,c,A)
 box(X,Y,Z+h*.5,w*.17,d*1.10,h+.08*S,gold,A);box(X,Y,Z+h*.5,w*1.10,d*.17,h+.08*S,gold,A)
 for k in [-1,1]:
  line([(X+cos(A)*k*.071*S*(1-cos(t)),Y+sin(A)*k*.071*S*(1-cos(t)),Z+h+.08*S+.045*S*sin(t)) for t in np.linspace(0,2*pi,20)],.014*S,gold,8)
# Five distinct letter boxes rather than crowding the plaza, distributed across districts.
for target,view in [((-5,-7.5),(3,-32,22.5)),((-23,-11),(-16.8,-25.91,10.89)),((-27.0,3.4),(-12.3,-13.8,26.45)),((-17,23),(-8,.6,28.53)),((31,-1),(29.65,-32.4,22.16)),((18,-16),(42.7,-54.2,25.7)),((-10,-21),(2,-60.9,22.25)),((25,14),(12,3.2,29.45))]:
 if sum(q[4]=='mailbox' for q in decorSites)>=5:break
 q=chooseDecor(target,.48,1.50,'mailbox',8.0,8.5,view)
 if q:mailbox(*q)
# Nutcracker sentry by the amusement park: painted wood, tall hat, gold buttons.
q=chooseDecor((-20,15),.64,2.0,'nutcracker',10.0,6.0,(-8,.6,28.53))
if q is None:q=chooseDecor((-20,15),.64,2.0,'nutcracker',11.0,6.0,(0,-19,22))
if q is None:q=chooseDecor((-20,15),.64,2.0,'nutcracker',17.0,6.0,None)
if q:
 X,Y,Z=q
 cyl(X,Y,Z,.35,.14,'544537',n=16)
 for k in [-1,1]:
  box(X+k*.115,Y,Z+.29,.20,.23,.46,'294a6b')
  box(X+k*.115,Y-.055,Z+.12,.23,.31,.19,'35343b')
 box(X,Y,Z+.74,.55,.30,.52,'a52f34')
 for k in [-1,1]:
  cyl(X+k*.30,Y,Z+.56,.095,.51,'a52f34',n=12);cyl(X+k*.30,Y,Z+.53,.099,.10,gold,n=12)
  orb(X+k*.17,Y-.11,Z+1.23,.045,.022,.05,'f2c2a1',12,8)
 box(X,Y,Z+.84,.56,.32,.10,'3d3439')
 box(X,Y-.172,Z+.84,.14,.036,.09,gold)
 for k in range(3):orb(X,Y-.164,Z+.92+k*.056,.028,.022,.028,gold,12,8)
 orb(X,Y,Z+1.22,.235,.19,.23,'f0be96',24,16)
 box(X,Y-.193,Z+1.13,.16,.04,.095,'f4e6cb')
 for k in [-1,1]:orb(X+k*.079,Y-.172,Z+1.27,.027,.022,.027,dark,12,8)
 cyl(X,Y,Z+1.43,.23,.49,'314765',.23,n=20);cyl(X,Y,Z+1.43,.26,.075,gold,n=20)
 orb(X,Y,Z+1.94,.085,.085,.10,gold,16,12)
# Eight gift clusters at quieter corners; each parcel is inside the checked circular footprint.
for j,target in enumerate([(-8,-5),(8,-6),(-21,-14),(-29,6),(-18,22),(5,24),(25,13),(35,-10),(21,-18),(-11,-25),(-23,-26),(4,-15),(-14,3)]):
 if sum(q[4]=='parcel' for q in decorSites)>=8:break
 q=chooseDecor(target,.68,.95,'parcel',5.5,5.0)
 if q:
  X,Y,Z=q
  decorGift(X-.22,Y+.03,Z-.015,['9f3435','355e49','47768a'][j%3],.26,1.15)
  decorGift(X+.20,Y-.11,Z-.010,['355e49','8c3f55','d3ab66'][j%3],-.15,.88)
  if j%2==0:decorGift(X+.18,Y+.24,Z-.025,'9f3435',.45,.68)
# A two-snowman family in the open square along the final sleigh approach.
q=chooseDecor((-4,-10),.77,1.75,'snowfamily',8.0,6.0,(3,-32,22.5))
if q:
 X,Y,Z=q
 for dx,sc0,C in [(-.35,1.,'a52f34'),(.36,.68,'376c5f')]:
  xx=X+dx;yy=Y
  orb(xx,yy,Z+.38*sc0,.32*sc0,.30*sc0,.38*sc0,snow,24,16)
  orb(xx,yy,Z+.93*sc0,.25*sc0,.245*sc0,.28*sc0,snow,24,16)
  cyl(xx,yy,Z+.76*sc0,.26*sc0,.095*sc0,C,n=20)
  box(xx+.16*sc0,yy-.24*sc0,Z+.65*sc0,.13*sc0,.09,.25*sc0,C)
  for k in [-1,1]:
   orb(xx+k*.075*sc0,yy-.205*sc0,Z+.98*sc0,.025,.026,.025,dark,10,6)
   tube((xx+k*.22*sc0,yy,Z+.50*sc0),(xx+k*.36*sc0,yy-.07,Z+.70*sc0),.026,'8a5a38',n=8)
  tube((xx,yy-.23*sc0,Z+.92*sc0),(xx,yy-.38*sc0,Z+.91*sc0),.045*sc0,'d88a32',.007,n=12)
  cyl(xx,yy,Z+1.18*sc0,.23*sc0,.08*sc0,dark,n=16);cyl(xx,yy,Z+1.24*sc0,.155*sc0,.19*sc0,dark,n=16)
print('DECOR_SITES',[(q[4],round(q[0],1),round(q[1],1)) for q in decorSites])
# Child-sized toboggan on a quiet patch. Smaller scale and checked footprint retain the earlier detail.
for target in [(-30.4,-18.1),(-34,-20.4),(-18,-17.9),(-12.6,-9.2),(-25,-25),(-7,-26),(-33,0),(-25,20),(-10,-11)]:
 q=chooseDecor(target,.78,.70,'toboggan',7.2)
 if q is None:continue
 X,Y,Z=q
 for k in [-1,1]:
  yy=Y+k*.22
  line([(X-.49,yy,Z+.067),(X+.338,yy,Z+.067),(X+.51,yy,Z+.135),(X+.56,yy,Z+.248)],.036,'815b42',10)
  for a in [-1,1]:tube((X+a*.29,yy,Z+.075),(X+a*.29,yy,Z+.247),.028,'684531',n=8)
 for k in range(5):box(X,Y+(k-2)*.092,Z+.255,.88,.084,.053,'b38859')
 tube((X-.375,Y-.218,Z+.248),(X-.375,Y+.218,Z+.248),.029,'694a3a',n=8)
 line([(X+.465,Y-.15,Z+.27),(X+.668,Y-.09,Z+.098),(X+.728,Y+.038,Z+.075),(X+.473,Y+.15,Z+.27)],.014,'b19a73',8)
 break
flush('旅行印记')
bpy.context.view_layer.update()
# Four winter wind turbines on the high Cuiyun ridge, behind and clear of the cableway.
group('35 · 翠云山风力发电机')
bpy.context.view_layer.update();wd=bpy.context.evaluated_depsgraph_get();ws=bpy.context.scene
windSites=[]
def wground(X,Y):
 h=ws.ray_cast(wd,Vector((X,Y,60)),Vector((0,0,-1)),distance=65)
 return (h[1].z,h[4].name) if h[0] else (-99,'')
for i,(tx,ty,H,R0) in enumerate([(-19,44.4,7.5,3.25),(-7,46,7.9,3.37),(4,46.2,8.25,3.55),(15.0,47.0,8.1,3.08)]):
 opts=[]
 for dx in [0,-.5,.5,-1,1,-1.5,1.5,-2,2,-2.75,2.75]:
  for dy in [0,.5,-.5,1,-1,1.5,-1.5,2,-2]:
   X,Y=tx+dx,ty+dy
   if math.hypot(X,Y)>51.4 or Y<42.0:continue
   Z,ob=wground(X,Y)
   if Z<12 or not (ob.startswith('雪谷地形') or ob.startswith('雪脊花岗岩')):continue
   sample=[wground(X+.60*cos(a),Y+.60*sin(a)) for a in np.linspace(0,2*pi,12,endpoint=False)]
   if any(not (n.startswith('雪谷地形') or n.startswith('雪脊花岗岩')) for zz,n in sample):continue
   if max(abs(zz-Z) for zz,n in sample)>1.05:continue
   # full rotor disk must clear all terrain, evergreens and cableway with margin.
   yaw=.10;hx=X+sin(yaw)*.62;hy=Y-cos(yaw)*.62;hub=Z+H
   ok=True
   for x0 in np.linspace(-R0,R0,19):
    low=hub-sqrt(max(0,R0*R0-x0*x0))
    for off in [-.22,0,.22]:
     if wground(hx+x0*cos(yaw)+off*sin(yaw),hy+x0*sin(yaw)-off*cos(yaw))[0]>low-.40:ok=False
   if not ok:continue
   opts.append((dx*dx+dy*dy+.65*max(abs(zz-Z) for zz,n in sample),X,Y,Z))
 if not opts:raise RuntimeError('No clear wind turbine site '+str(i))
 _,X,Y,Z=min(opts);yaw=.10;hub=Z+H;hx=X+sin(yaw)*.62;hy=Y-cos(yaw)*.62
 windSites.append([X,Y,Z,H,R0,hx,hy,hub])
 # Foundation contacts the actual snow/rock surface; tapered steel tower and maintenance door.
 cyl(X,Y,Z-.44,.51,.64,'9ba8ae',.42,32)
 cyl(X,Y,Z+.12,.32,H-.19,'e1e5e7',.163,32)
 cyl(X,Y,Z+.14,.335,.16,'b6c2c9',.335,32)
 box(X,Y-.308,Z+.64,.16,.036,.72,'82929b',yaw)
 # Nacelle aligns with the local wind direction; hub and rotor axis sit ahead of the tower.
 cx=X+sin(yaw)*.12;cy=Y-cos(yaw)*.12
 orb(cx,cy,hub,.30,.53,.31,'e1e5e7',24,16)
 tube((X,Y,hub),(hx,hy,hub),.175,'c2cbd0',.18,24)
 orb(hx,hy,hub,.235,.20,.235,'e9eef0',24,16)
 # A discreet aviation obstruction marker, not a bright decorative lamp.
 orb(X-sin(yaw)*.22,Y+cos(yaw)*.22,hub+.32,.055,.055,.055,'a43734',12,8)
 # Three sculpted, slightly swept, tapering aerofoil blades. Cyclic quaternion rotation around one shared axis.
 phase=.26+i*.67;period=11.2+i*.8
 def spin(t,hx=hx,hy=hy,hub=hub,phase=phase,yaw=yaw):
  return (hx,hy,hub),Quaternion((0,0,1),yaw)@Quaternion((0,1,0),phase+2*pi*t)
 with moving('翠云风轮%02d'%i,(0,0,0),period,spin):
  for blade in range(3):
   B=Matrix.Rotation(blade*2*pi/3,3,'Y');verts=[];faces=[]
   for fr,w,t0,sweep in [(.065,.13,.10,.0),(.20,.24,.080,.0),(.39,.25,.058,.03),(.63,.19,.042,.075),(.83,.113,.028,.11),(1.,.025,.013,.16)]:
    rr0=R0*fr;pitch=.32*(1-fr)+.04
    for u,v in [(1,0),(0,1),(-1,0),(0,-1)]:
     xx=sweep+u*w*cos(pitch)-v*t0*sin(pitch);yy=u*w*sin(pitch)+v*t0*cos(pitch)
     verts.append(tuple(B@Vector((xx,yy,rr0))))
   faces.append((3,2,1,0))
   for j in range(5):
    for k in range(4):faces.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
   faces.append((20,21,22,23));mesh('eef1ef',verts,faces)
flush('翠云山风电')
print('WIND_SITES',windSites)
# Staggered fireworks over western, northern and eastern mountains rather than one resort.
fireworkSites=[[-41,20,27.8],[-31,36,34.6],[-20,46,36.8],[-4,48,38.0],[15,46,36.6],[29,36,32.5],[42,18,26.4]]
group('05 · 九处机位')
cams=[]
offsets=[(10.8,-11,6.4),(25,-19,17),(20,-24,16),(5,-40,17.5),(-12,-22,16),(-8,-30,17),(17,-29,22),(11,-30,18),(3,-32,13)]
targets=[(-27.6,-14.91,4.49),(-37.3,5.2,9.45),(-28,24.6,12.53),(0,33,19.7),(24,25.2,13.45),(37.65,-2.4,5.16),(25.7,-25.2,3.7),(-9,-30.9,4.25),(0,0,9.5)]
for i,(tar,off) in enumerate(zip(targets,offsets)):
 cd=bpy.data.cameras.new(names[i]);cam=obj('%02d '%(i+1)+names[i],cd)
 cam.location=Vector(tar)+Vector(off);cam.rotation_euler=(Vector(tar)-cam.location).to_track_quat('-Z','Y').to_euler()
 cd.lens=[27,28,28,25,27,28,26,27,25][i]
 cams.append(dict(name=names[i],folder=names2[i],date=dates[i],pos=list(cam.location),tar=tar,lens=cd.lens,index=K[i]*18))
 if i==0:sc.camera=cam
group('06 · 月光')
sun=bpy.data.lights.new('月光','SUN');sun.energy=3;sun.angle=.2;ob=obj('主光',sun);ob.rotation_euler=(.55,-.55,-.45)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.clip_end=1000;sp.region_3d.view_distance=138;sp.region_3d.view_rotation=Vector((0,110,-93)).to_track_quat('-Z','Y');sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
group('30 · 圣诞邮差')
from contextlib import contextmanager
@contextmanager
def puppet(name,X,Y,Z):
 global geo
 old=geo;geo=defaultdict(lambda:[[],[]]);yield
 root=obj(name,None);root.location=(X,Y,Z)
 for c,(v,f) in geo.items():
  if not f:continue
  me=bpy.data.meshes.new(name+c);me.from_pydata(v,[],f);me.materials.append(mat(c));me.update()
  for poly in me.polygons:poly.use_smooth=True
  child=obj(name+'Part'+c,me);child.parent=root
 geo=old
ruby='b6192a';fur='fff6df';leather='411f21'
with puppet('NoelSled',-22,-13,2.21):
 for k in [-1,1]:
  y=k*.496
  line([(-1.13,y,.18),(-.99,y,.09),(.92,y,.09),(1.19,y,.23),(1.26,y,.41),(1.14,y,.52),(1.04,y,.44)],.06,gold)
  for x0 in [-.73,.64]:tube((x0,y,.12),(x0,y,.49),.056,gold)
  # Curved sleigh side with lacquered panel and continuous carved rim.
  top=[(-1.02,1.18),(-.80,1.07),(-.48,.94),(-.12,.84),(.31,.80),(.69,.86),(.95,1.03)]
  bot=[(-1.02,.47),(-.80,.45),(-.48,.46),(-.12,.47),(.31,.47),(.69,.49),(.95,.54)]
  for j in range(len(top)-1):
   for yy in [y-.042,y+.042]:
    mesh(ruby,[(bot[j][0],yy,bot[j][1]),(bot[j+1][0],yy,bot[j+1][1]),(top[j+1][0],yy,top[j+1][1]),(top[j][0],yy,top[j][1])],[(0,1,2,3)])
  line([(x,y,z) for x,z in top],.047,gold,12)
  line([(x,y+k*.052,z+.09) for x,z in bot],.034,'c69148',10)
  for j in range(3):
   cx=-.61+j*.49;cz=.665
   Q=[(cx+.17*cos(t),y+k*.064,cz+.095*sin(t)) for t in np.linspace(0,2*pi,25)]
   line(Q,.018,gold,8);orb(cx,y+k*.069,cz,.036,.025,.037,'d6ae61',14,10)
  for a in range(9):orb(-.8+a*.199,y*1.11,.619,.035,.036,.034,light)
  for x0 in [-.83,.79]:cyl(x0,y,.86,.077,.18,light)
 box(0,0,.472,1.96,1.05,.18,wood);box(-.91,0,.83,.12,1.06,.74,ruby)
 box(.92,0,.75,.11,1.01,.54,ruby)
 # Low crossbar attaches four individual trace lines. It does not enter the deer.
 tube((1.11,-.61,.74),(1.11,.61,.74),.057,'9c623c',.057,16)
 for yy in [-.60,-.34,.34,.60]:
  line([(1.16+.035*cos(t),yy,.78+.035*sin(t)) for t in np.linspace(0,2*pi,19)],.012,gold,8)
 for yy in [-.39,.39]:tube((.92,yy,.70),(1.11,yy,.74),.047,'a77a41',n=10)
 box(.06,0,.64,.66,.86,.27,'7b1720')
 orb(-.51,0,.934,.413,.42,.485,'996635',20,12)
 cyl(-.54,0,1.28,.17,.24,'9b5a32',.28);cyl(-.54,0,1.34,.216,.055,gold)
with puppet('NoelSanta',-21.78,-13,2.61):
 orb(0,0,.81,.368,.378,.476,ruby,24,16)
 cyl(0,0,.525,.325,.097,fur,.366,28);cyl(0,0,.773,.377,.104,leather,.374,28)
 box(.378,0,.82,.05,.161,.118,gold)
 box(.407,0,.82,.022,.105,.067,leather)
 for z in [.947,1.057,1.146]:
  orb(.322,0,z,.033,.039,.037,gold,16,12)
 for side in [-1,1]:
  line([(.11,side*.327,.62),(.17,side*.33,.70),(.19,side*.31,.76)],.022,'8e1930',10)
  orb(.366,side*.144,1.437,.010,.011,.011,white,10,8)
 for k in [-1,1]:
  for j in range(5):orb(.184-.055*j,k*(.192+j*.025),1.244,.132,.096,.163,fur)
 orb(.04,0,1.389,.286,.295,.303,'f7ba8b',36,24)
 for k in [-1,1]:
  orb(.03,k*.275,1.424,.066,.071,.089,'eaa477',24,16)
  orb(.038,k*.298,1.425,.036,.028,.053,'be795e',18,12)
 # Front seam in softly contrasting wool and stitched coat trim.
 line([(.321,0,.92),(.345,0,1.03),(.309,0,1.14),(.224,0,1.235)],.032,'f4e8d3',12)
 for k in [-1,1]:
  for q in range(7):orb(.325-.012*q,k*.122,.54+q*.035,.014,.022,.010,'ce4345',10,8)
 for k in [-1,1]:
  orb(.299,k*.112,1.434,.031,.03,.036,'1c2031')
  orb(.292,k*.113,1.49,.044,.085,.023,fur)
  orb(.32,k*.086,1.301,.061,.13,.059,fur)
  orb(.279,k*.169,1.35,.051,.054,.045,'ee8065')
 for j in range(9):
  a=(j-4)*.324;orb(.276*cos(a)+.043,.276*sin(a),1.185-.092*cos(a),.092,.109,.16,fur,12,8)
 orb(.352,0,1.364,.075,.068,.062,'ec8661',24,14)
 for side in [-1,1]:
  orb(.292,side*.204,1.366,.042,.031,.042,'f2a071',20,12)
  for j in range(5):
   a=j*.27;orb(.235+.10*cos(a),side*(.065+.037*j),1.257-.022*j,.075,.047,.094,fur,15,9)
 orb(.306,0,1.227,.034,.048,.019,'75342d',18,12)
 # Sculpted, tapering moustache and beard locks, fine wire spectacle rims.
 for k in [-1,1]:
  for j in range(5):
   y=k*(.047+j*.044);x=.274-.009*j;z=1.27+.013*j
   tube((x+.025,y,z),(x,y+k*.017,z-.089),.036,'fff6df',.018,12)
   tube((x,y+k*.017,z-.089),(x-.043,y+k*.031,z-.147),.018,'efe5d2',.006,10)
  Q=[(.324,k*.112+.059*cos(t),1.434+.050*sin(t)) for t in np.linspace(0,2*pi,33)]
  line(Q,.008,'bf9054',8)
  tube((.324,k*.173,1.443),(.19,k*.282,1.471),.007,'bf9054',n=8)
 line([(.327,-.054,1.453),(.343,0,1.473),(.327,.054,1.453)],.007,'bf9054',8)

 cyl(.01,0,1.56,.311,.324,ruby,.132,28)
 tube((.01,0,1.82),(-.253,.046,1.916),.172,ruby,.093,18)
 tube((-.253,.046,1.916),(-.38,.091,1.74),.108,ruby,.037,16)
 for j in range(22):orb(.295*cos(j*pi/11),.295*sin(j*pi/11),1.584,.077,.077,.073,fur)
 orb(-.386,.095,1.715,.108,.108,.106,fur)
for k in range(2):
 side=-1 if k==0 else 1
 with puppet('NoelArm'+str(k),-21.78,-13+side*.284,3.67):
  orb(.015,0,0,.15,.14,.15,ruby,24,16)
  tube((0,0,0),(.25,side*.077,-.15),.118,ruby,.113,18)
  tube((.235,side*.071,-.14),(.323,side*.051,-.202),.123,fur,.118,18)
  orb(.392,side*.031,-.217,.111,.105,.11,green,24,16)
  orb(.443,-side*.015,-.20,.047,.049,.060,green,24,16)
  for j in range(3):line([(.419+j*.018,side*.084,-.224),(.438+j*.011,side*.061,-.253)],.007,'183e38',8)
  loop(.31,side*.052,-.19,.109,'f2e6d1',.015,24)
for k in range(2):
 with puppet('NoelBoot'+str(k),-21.78,-13+(k-.5)*.297,3.155):
  cyl(0,0,-.39,.105,.40,ruby);cyl(0,0,-.454,.11,.225,leather)
  orb(.054,0,-.469,.164,.106,.076,leather,24,14);orb(.063,0,-.513,.167,.112,.035,dark,24,10)
 with puppet('NoelDeer'+str(k),-19.61,-13+(k-.5)*.95,2.21):
  coat=['915334','a56e49'][k]
  orb(0,0,.862,.53,.228,.269,coat,28,18);orb(-.49,0,.87,.19,.213,.234,coat,24,16)
  orb(-.545,0,.997,.145,.102,.133,'e2c29a',26,18)
  orb(-.625,0,.988,.117,.087,.096,coat,22,16)
  for side in [-1,1]:
   orb(-.20,side*.177,.78,.315,.071,.134,'d3a579',28,18)
   orb(.18,side*.19,.86,.187,.061,.182,coat,28,18)
   for j in range(4):orb(-.28+j*.093,side*.205,.957,.034,.012,.021,'bea17a',12,8)
  orb(.274,0,.941,.241,.229,.287,coat,24,16)
  orb(.50,0,1.116,.137,.187,.258,'d6af86',24,14)
  tube((.303,0,.878),(.536,0,1.39),.22,coat,.123,16)
  tube((.413,0,1.122),(.448,0,1.201),.205,ruby,.189,16)
  orb(.633,0,1.11,.08,.082,.078,gold)
  orb(.574,0,1.443,.248,.169,.207,coat,32,20);orb(.761,0,1.391,.174,.135,.11,'e6bd8e',28,16)
  orb(.913,0,1.41,.073,.085,.062,ruby if k else dark)
  for a in [-1,1]:
   orb(.675,a*.145,1.504,.035,.029,.039,'171f2a',20,14)
   orb(.686,a*.167,1.517,.011,.008,.013,'f0e6cf',12,8)
   orb(.462,a*.19,1.635,.093,.064,.119,coat,20,12)
   orb(.473,a*.223,1.65,.065,.035,.079,'d4a17b',18,10)
   orb(.82,a*.091,1.391,.017,.012,.014,leather,12,8)
   tube((.496,a*.095,1.57),(.4,a*.254,1.721),.072,coat,.013)
   line([(.54,a*.07,1.58),(.452,a*.143,1.751),(.411,a*.24,1.901),(.287,a*.287,2.06)],.031,'cca26c')
   for j in range(3):
    X=.46-j*.062;Y=a*(.146+j*.057);Z=1.75+j*.10
    tube((X,Y,Z),(X+.12,a*(.25+j*.065),Z+.19),.025,'deb47a',.009,10)
   tube((.34,a*.26,1.97),(.19,a*.38,2.14),.023,'deb47a',.008,9)
   # Leather trace strap with sewn edge and a separate flank attachment ring.
   Q=[(-.56,a*.273,.89),(-.30,a*.251,.92),(.06,a*.238,.99),(.30,a*.213,1.085)]
   line(Q,.030,leather,10)
   line([(x,y+a*.015,z+.021) for x,y,z in Q],.009,'b08a5e',8)
   line([(-.55+.04*cos(t),a*.29,.89+.04*sin(t)) for t in np.linspace(0,2*pi,23)],.011,gold,8)
   tube((.33,a*.203,1.08),(.41,a*.184,1.23),.041,'8b3331',.036,14)
   orb(.31,a*.238,1.067,.044,.026,.047,gold,16,12)
   # Additional slender antler tine and shading inside the ear.
   tube((.42,a*.23,1.88),(.47,a*.29,2.08),.019,'d5b58a',.006,12)
   tube((.37,a*.27,2.00),(.29,a*.32,2.16),.018,'dec098',.006,12)
   orb(.473,a*.242,1.65,.036,.014,.055,'94634b',16,12)
  # Broad padded girth wraps the body without crossing the legs.
  line([(-.12,.235*cos(t),.862+.274*sin(t)) for t in np.linspace(0,2*pi,44)],.028,'623129',10)
  for yy in [-.14,0,.14]:orb(.43,yy,1.10,.044,.043,.046,'d29b50',18,12)
 for j in range(4):
  with puppet('Hoof'+str(k)+str(j),-19.61+(.314 if j<2 else -.32),-13+(k-.5)*.95+(j%2-.5)*.265,3.023):
   x0=.065 if j<2 else -.095
   tube((0,0,0),(x0,0,-.377),.081,coat,.061)
   tube((x0,0,-.377),(.01,0,-.731),.059,coat,.039)
   orb(.028,-.036,-.745,.090,.044,.073,leather,20,12)
   orb(.028,.036,-.745,.090,.044,.073,leather,20,12)
   line([(-.045,0,-.755),(.102,0,-.755)],.008,'2a2323',8)
with puppet('NoelTraces',-22,-13,2.21):
 for k in [-1,1]:
  for a in [-1,1]:
   y0=k*.47+a*.13;y1=k*.475+a*.29
   line([(1.16+.68*t,y0+(y1-y0)*t,.78+(.89-.78)*t-.15*4*t*(1-t)) for t in np.linspace(0,1,35)],.024,'96633e',10)
with puppet('NoelGift',-24.29,-14.75,2.31):
 box(0,0,.384,.841,.84,.753,ruby);box(0,0,.71,.911,.903,.153,'da2936')
 for a in [0,pi/2]:
  box(0,0,.404,.151,.93,.8,gold,a)
  for k in [-1,1]:line([(k*.184*cos(a)*(1-cos(t)),k*.184*sin(a)*(1-cos(t)),.834+.106*sin(t)+.064*(1-cos(t))) for t in np.linspace(0,pi*2,22)],.046,light)
 orb(0,0,.874,.104,.114,.109,gold)

sc.frame_set(1)
json.dump(dict(doors=doors,giftPoints=giftPoints,entryProfiles=entryProfiles,mountainLights=mountainLights,streetLights=streetLights,archCenters=archCenters,smokeSites=smokeSites,fountainSite=fountainSite,decorSites=decorSites,windSites=windSites,fireworkSites=fireworkSites,stairs=stairs.tolist(),cams=cams,path=P.round(4).tolist(),tracks=tracks,ring=ring.tolist(),people=crowdPts,benches=seats),open('route.json','w',encoding='utf8'),ensure_ascii=False)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Christmas-Memories-V12.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.abspath('town.glb'),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False,export_materials='EXPORT')
