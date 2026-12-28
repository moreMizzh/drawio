style='c'
from pathlib import Path
import numpy as np,json
import os
assets=Path(__file__).resolve().parent/'assets'
out=assets.parent/'build'
out.mkdir(exist_ok=True)
pr=json.loads((assets/'figure.json').read_text())
P,S=np.asarray(pr['ct']),np.asarray(pr['shape'])
dots=pr['centers']
assert P.shape==(5,6)
import matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties,fontManager
for f in Path(os.getenv('FIGURE_FONT_DIR', str(assets/'fonts'))).glob('*.ttf'):
    if f.name.lower() in ('arial.ttf','arialbd.ttf'):fontManager.addfont(str(f))
face=next((f for f in ['Arial','Liberation Sans','DejaVu Sans'] if f in fontManager.get_font_names()),'DejaVu Sans')
from PIL import Image
from matplotlib.patches import Circle
mpl.rcParams.update({'svg.fonttype':'path','pdf.fonttype':42,'lines.solid_capstyle':'butt'})
ink='#162940';mut='#52647A';base='#975035';full='#00756D';grid='#CCD6DE'
def start(h,w=820):
 global fig,ax
 fig=plt.figure(figsize=(w/254,h/254))
 ax=fig.add_axes([0,0,1,1],xlim=(0,w),ylim=(h,0));ax.axis('off')
def txt(x,y,s,size=8,c=ink,b=False,a='center'):
 titlebit=size>=9.3 and '$' not in s and s!='Σ'
 formula='$' in s
 size=max(7.65,size) if not formula else size+.45
 if titlebit:size=9.15
 family='Times New Roman' if style=='b' else face
 if style=='b':size+=.45
 fp=FontProperties(family=family,weight='bold' if titlebit or s in ('a','b','c','d') else 'normal',size=size)
 col='white' if c=='white' else (mut if c==mut else ink)
 ax.text(x,y,s,color=col,fontproperties=fp,ha=a,va='center',zorder=8)
CONNECTOR='#000000'
def line(x,y,u,v,c=grid,w=.55,ls='-',z=1):
 ax.plot([x,u],[y,v],lw=w,color=c,ls=ls,zorder=z)
def dot(x,y,r,c,edge='white',w=.7,z=5):
 ax.add_patch(Circle((x,y),r,fc=c,ec=edge,lw=w,zorder=z))
def img(k,x,y,w,h):
 pic=Image.open(assets/(k+'.png'))
 ax.imshow(pic,extent=(x,x+w,y+h,y),zorder=2)

from matplotlib.patches import Rectangle,FancyBboxPatch
from matplotlib.colors import LinearSegmentedColormap
vio='#594F99'; lt='#F2F4FA';sea='#E8F5F2';orange='#AE5929'
cmap=LinearSegmentedColormap.from_list('evidence',['#EEF2F6','#98B5CA','#294774'])
def box(x,y,w,h,fc,ec='none',r=6,z=0):
 if w>110 and h>45:
  if style=='b':return
  fc='#F1F3F5' if style=='a' else '#F6F7F8'
  if w>400:fc='white';ec='#80878E'
  elif style=='c':ec='#B0B7BE'
 ax.add_patch(Rectangle((x,y),w,h,fc=fc,ec=ec,lw=.45,zorder=z))
def save(n,cap):
 for ext in ['svg']:fig.savefig(out/(n+'.'+ext),dpi=400)
 
 fig.canvas.draw()
 for t in ax.texts:
  b=t.get_window_extent(fig.canvas.get_renderer()); assert b.x0>=-1 and b.y0>=-1 and b.x1<=fig.bbox.width+1 and b.y1<=fig.bbox.height+1,t.get_text()
 plt.close()
def heat(x,y,dx,dy,m):
 for j in range(5):
  for i in range(6):
   box(x+i*dx-dx/2+2,y+j*dy-dy/2+2,dx-4,dy-4,cmap(np.sqrt(m[j,i])),r=4)

from matplotlib.patches import Polygon
from matplotlib.colors import to_rgb
ink='#1D2024';mut='#43484D';navy='#2B3037';bl='#34678F';cy='#538D9F';vi='#63558D';te='#247C71';orng='#B4652C';rose='#A76465';mid='#515862';gr='#C6CAD0'
mpl.rcParams.update({'mathtext.fontset':'stix','svg.hashsalt':'v4'})

def mix(c,t,c2='#FFFFFF'):
 return tuple((1-t)*np.asarray(to_rgb(c))+t*np.asarray(to_rgb(c2)))
def poly(points,c,ec='none',lw=.4,z=5):
 ax.add_patch(Polygon(points,closed=True,fc=c,ec=ec,lw=lw,zorder=z,joinstyle='miter'))
# Every drawn arrow has the same physical geometry (coordinates in 0.1 mm).
HEAD_LENGTH, HEAD_WIDTH, SHAFT_PT = 8.6, 7.2, .53
arrow_records=[]
def wire(pts,c=mid,w=SHAFT_PT,tip=True,ls='-',z=3):
    xy=np.array(pts,dtype=float)
    if tip:
        delta=xy[-1]-xy[-2]
        length=np.linalg.norm(delta)
        assert length>=HEAD_LENGTH,pts
        u=delta/length
        normal=np.array([u[1],-u[0]])
        point=xy[-1].copy()
        foot=point-HEAD_LENGTH*u
        span=HEAD_WIDTH/2*normal
        w=SHAFT_PT
        # Stop the line inside the filled head to avoid a squared-off tip.
        xy[-1]=foot+u*HEAD_LENGTH*.18
    ax.plot(*xy.T,lw=w,ls=ls,color=CONNECTOR,zorder=z,solid_joinstyle='miter',solid_capstyle='butt',dash_capstyle='butt')
    if tip:
        poly([point,foot+span,foot-span],CONNECTOR,'none',0,z+1)
        tag=f'arrowhead-{len(arrow_records)+1:02d}'
        ax.patches[-1].set_gid(tag)
        arrow_records.append((ax.lines[-1],ax.patches[-1]))
def arr(x,y,X,Y,c=mid):
    wire([(x,y),(X,Y)])
def joint(x,y,c=mid,r=4):
 dot(x,y,r,CONNECTOR,CONNECTOR,0,6)
def plus(x,y,c=mid,r=16):
 c=CONNECTOR
 dot(x,y,r,'white',c,.75,5)
 line(x-r*.54,y,x+r*.54,y,c,.78,z=7);line(x,y-r*.54,x,y+r*.54,c,.78,z=7)
def title(x,y,k,t,c):
 txt(x+1,y,'('+k+')',8.45,ink,True,'left')
 txt(x+51,y,t,9.45,ink,True,'left')
def stacked(x,y,w,h,d,col,tiles=0):
 dx=d;dy=-d*.60
 y=y-h/2-dy/2
 poly([(x,y),(x+dx,y+dy),(x+dx+w,y+dy),(x+w,y)],mix(col,.63),'white',.28)
 poly([(x+w,y),(x+dx+w,y+dy),(x+dx+w,y+dy+h),(x+w,y+h)],mix(col,.12,ink),'white',.24)
 poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],mix(col,.28),'white',.28)
 if tiles:
  for j in range(1,tiles):
   line(x+j*w/tiles,y,x+j*w/tiles,y+h,mix(col,.48),.21,z=6)
   line(x,y+j*h/tiles,x+w,y+j*h/tiles,mix(col,.48),.21,z=6)
def cnn(x,y,c,sp=52,m=1):
 for i in range(4):
  stacked(x+sp*i,y,[11,15,22,26][i]*m,[93,71,49,31][i]*m,[28,24,20,16][i]*m,mix(c,[.39,.23,.09,0][i]),[5,4,3,2][i])
def strip(x,y,w,h,c,n=6,vert=False,seed=0):
 for j in range(n):
  co=mix(c,[.53,.12,.34,0,.70,.25,.43,.04][(3*seed+j)%8])
  if vert:box(x-w*.5,y-h*.5+j*h/n+1,w,h/n-2,co,r=2,z=5)
  else:box(x-w*.5+j*w/n+1,y-h*.5,w/n-2,h,co,r=2,z=5)
def att_grid(x,y,mask):
 for j in range(5):
  for i in range(5):
   c=vi if mask else bl
   col=mix(c,.85) if mask and j<i else mix(c,.11+.48*((j*23+i*11+5)%7)/7)
   box(x-48+19.2*i+1,y-48+19.2*j+1,17.2,17.2,col,r=1.5,z=6)
def ffn(x,y):
 for a in range(2):
  for j in range([3,6][a]):
   for k in range([6,3][a]):
    line(x+36*(a-1),y+(j-[1,2.5][a])*17,x+36*a,y+(k-[2.5,1][a])*17,mix(vi,.54),.25,z=4)
 for a,n in enumerate([3,6,3]):
  for j in range(n):dot(x+36*(a-1),y+(j-(n-1)*.5)*17,6.5,vi if a==1 else mix(vi,.35),'white',.2,7)
def field(x,y,dx,dy,m,c):
 for j in range(5):
  for i in range(6):
   box(x+i*dx+1.4,y+j*dy+1.4,dx-2.8,dy-2.8,mix(c,.94-.94*np.sqrt(m[j,i])),r=2,z=6)

start(1310,1714.5)
ax.set_ylim(1045,-265)
# Matrix cells use three side lengths in tenths of a millimetre.
# Small: compact channels and pooling. Medium: feature/trajectory tiles.
# Large: probabilities. A 0.2 mm gutter separates adjacent cells.
SM,MD,LG=11.,16.,18.
PAD=1.
PS,PM,PL=(s+2*PAD for s in (SM,MD,LG))

def tophead(x,y,stage,name):
 txt(x,y,stage,9.5,ink,True,'left')
 txt(x+144,y,name,9.15,ink,False,'left')
tophead(5,-241,'Stage A','Instance extraction')
tophead(901,-241,'Stage B','Identity inference')
line(865,-260,865,-125,gr,.55);line(865,-88,865,-27,gr,.55)
img('scan-source',7,-199,115.6,170)
img('scan-source',364,-199,115.6,170)
for e in dots:
 x=364+(float(e.get('cx'))-7)*115.6/180
 y=-199+(float(e.get('cy'))-104)*170/264.705882
 # Keep the detected center fixed and distinguish it on both dark and bright CT.
 dot(x,y,8.9*.85,'#171C21','none',0,5)
 dot(x,y,6.5*.85,'#FFB522','#FFFFFF',.54*.85,6)
black='#101010'
arr(141,-108,345,-108,black)
txt(243,-145,'Localize',8.2);txt(243,-73,'centers',8.2)
arr(499,-108,681,-108,black)
txt(590,-145,'Segment',8.2);txt(590,-73,'instances',8.2)
img('u3',698,-199,126,170)

heat_left,heat_pitch=1267-2.5*PL,PL
# Upper overview. Two streams into the assignment matrix.
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch
black='#111111'
def diamond(x,y,r,c):
    poly([(x-r,y),(x,y+r),(x+r,y),(x,y-r)],c,'white',.4,9)
wire([(830,-107),(899,-107),(899,-142),(939,-142)],black)
wire([(899,-107),(899,-78),(939,-78)],black)
joint(899,-107,black,3.8)
# Each observed token is drawn as a single vector, with four illustrative entries.
def token(x,y,tone,vals):
    for j,f in enumerate(vals):
        ax.add_patch(Rectangle((x-SM/2,y+(j-1.5)*PS-SM/2),SM,SM,fc=mix(tone,f),ec='#252B33',lw=.32,zorder=7))
rng=np.random.default_rng(1001)
for i in range(5):
    x=954+i*39
    token(x,-142,'#344760',rng.permutation([.12,.4,.68,.84]))
# Prototype symbols
for i in range(5):
    x=954+i*39
    y=-77
    vals=rng.permutation([.02,.33,.65,.85])
    for back in (1,0):
        for j,f in enumerate(vals):
            ax.add_patch(Rectangle((x-1-SM/2+back*4,y+(j-1.5)*PS-SM/2-back*4),SM,SM,fc=mix('#A46A30',f if not back else .94),ec='#62441F' if not back else '#AA8D6A',lw=.31,zorder=10-back))

wire([(1124,-142),(1150,-142),(1150,-107),(heat_left-8,-107)],black)
wire([(1129,-78),(1150,-78),(1150,-107)],black,tip=False)
joint(1150,-107,black,3.6)
txt(1032,-186,'Visual tokens',7.65)
txt(1032,-32,'Class prototypes',7.65)
# Shown submatrix: detections 1..5, identity classes L1..L5, unchanged 26-way normalization.
# One column per observed vertebra and one row per identity. Retain the
# square-root display scale used by the detail panel. No row rescaling.
heat_top=-108-2.5*heat_pitch
shades=LinearSegmentedColormap.from_list('evidence_blues',[
    (0.,'#EFF5FA'),(.08,'#D4E6F5'),(.18,'#B1D3ED'),(.36,'#82B7DF'),
    (.75,'#428BCC'),(.92,'#256DAF'),(1.,'#124C85')],N=1024)
assert np.all(np.isfinite(P)) and (P.min()>=0) and (P.max()<=1)
for j in range(5):
    for i in range(5):
        x,y=heat_left+j*heat_pitch,heat_top+i*heat_pitch
        col=shades(float(np.sqrt(P[j,i])))
        rect=Rectangle((x+PAD,y+PAD),LG,LG,
                       fc=col,ec=mix('#96B1C8',.36,col[:3]),lw=.21,zorder=4)
        rect.set_gid(f'ct-detection-{j+1}-class-{i+1}')
        ax.add_patch(rect)
arr(heat_left+5*PL+8,-108,1487,-108,black)
txt(1406,-145,'Decode',8.2);txt(1406,-73,'identities',8.2)
img('vertebrae',1500,-201,130,175.25)
# At the right edge the spinous processes slope caudally. Label their
# visible contours instead of projecting each body center across another bone.
for i,(edge,y) in enumerate([(1610,-163),(1605,-127),(1605,-98),(1593,-70),(1590,-42)]):
 line(edge+7,y,1650,y,CONNECTOR,.46,z=4)
 txt(1675,y,'L'+str(i+1),7.7)

overview_end=set(ax.get_children())
line(5,-10,1709,-10,gr,.56)
# The two learned branches feed
# a common alignment and placement; no third network and no final editor.
defaultInk='#20272E'
slate='#465D71'
steel='#607D94'
ch='#2D679B'
ochre='#A86729'
weak='#D2DCE4'
coal='#262D34'
ice='#F3F6F9'

def label(x,y,s,sz=7.7,bold=False,ha='center',color=ink):
    fp=FontProperties(family=face,size=sz,weight=('bold' if bold else 'normal'))
    ax.text(x,y,s,ha=ha,va='center',color=color,fontproperties=fp,zorder=12)
def rect(x,y,w,h,fill='white',edge='none',lw=.4,z=2):
    ax.add_patch(Rectangle((x,y),w,h,fc=fill,ec=edge,lw=lw,zorder=z))
def route(points,c=coal,wd=.6,t=True):
    wire(points,c,wd,tip=t,z=4)
def east(a,b,y,c=coal):
    route([(a,y),(b,y)],c)
def south(x,a,b,c=coal):
    route([(x,a),(x,b)],c)
def tensor(x,y,n,m,pitch,c,mask=False):
    for i in range(n):
        for j in range(m):
            v=(.21+.64*((7*i+3*j+2*i*j)%11)/10)
            if mask: v=.93 if j>i else (.06+.09*((i+j)%4))
            rect(x+(j-m/2)*pitch+.85,y+(i-n/2)*pitch+.85,pitch-1.7,pitch-1.7,mix(c,v),z=6)
def vec(x,y,n=5,s=PM,c=slate,seed=0):
    for j in range(n):
        f=[.18,.6,.37,.06,.78,.49][(j+seed)%6]
        rect(x-s/2+PAD,y+(j-n/2)*s+PAD,s-2*PAD,s-2*PAD,mix(c,f),z=6)
def vector(x,y,n=6,s=14,c=slate,seed=0):
    for j in range(n):
        f=[.18,.6,.37,.06,.78,.49][(j+seed)%6]
        rect(x+(j-n/2)*s+.6,y-s/2,s-1.2,s-1.2,mix(c,f),z=6)
# A 0.5 mm corner radius for computation boxes only. No extra padding.
box_extents=[]
def operator_box(x,y,w,h,fill,edge,lw,z=2):
    box_extents.append((x,y,w,h))
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=5',
                                fc=fill,ec=edge,lw=lw,zorder=z))
def block(x,y,w,h,s,fs=7.55):
    operator_box(x-w/2,y-h/2,w,h,ice,'#A6B6C2',.36)
    label(x,y,s,fs)
def chip(x,y,num,c=slate,r=18):
    dot(x,y,r,c,'white',.45,7)
    label(x,y,str(num),7.4,True,color='white')
def subhead(x,y,s):
    label(x,y,s,8.15,True)
def trunk_head(y,idx,s):
    label(6,y,idx,8.9,False,'left')
    label(57,y,s,9.15,True,'left')

trunk_head(30,'(a)','Intra-case autoregressive modeling')
line(5,537,1080,537,'#C3CDD5',.52)
line(1126,537,1709,537,'#C3CDD5',.52)
trunk_head(577,'(b)','Inter-case identity embedding')
# Keep raster sampling identical to V09/V10 on the overview strip.
raster_extent=ax.imshow(np.zeros((2,2,4),dtype=np.uint8),extent=(5,71,964,898),zorder=2)

# The pooled local vector supplies the query. The positions themselves are fixed.
steel0='#344760'
def arrow_short(x,y,X,Y):
    wire([(x,y),(X,Y)],z=4)

# Patch encoder with two pooling supports, both projected to the local token.
img('u10',9,89,119,119)
east(132,150,148.5)
cnn(154.5,148.5,steel,23.5,.755)
j0,j1=283,380
line(259.5,148.5,j0,148.5,CONNECTOR,SHAFT_PT,'-',4)
for n,yy in enumerate((116.,181.)):
    arrow_short(j0,yy,304,yy)
    line(j0,yy,j0,148.5,CONNECTOR,SHAFT_PT)
    for r in range(4):
        for s in range(4):
            f=(.21 if not n else (.11 if (r,s) in ((0,2),(1,1),(1,2),(2,1),(2,2),(2,3),(3,1)) else .88))
            rect(333.5+(s-2)*PS+PAD,yy+(r-2)*PS+PAD,SM,SM,mix(steel0,f),z=6)
    route([(362,yy),(j1,yy),(j1,148.5)],slate,SHAFT_PT,False)
joint(j0,148.5,slate,3)
joint(j1,148.5,slate,3)
east(j1,401,148.5)
vec(414,148.5,5,PM,slate)
label(68,239,'Patch')
label(193,239,'3D CNN',7.38)
label(333,71,'GAP',7.6)
label(330,239,'Masked GAP',7.18)

# 45 physical reference positions (z, y, x), projected to five parallel planes.
# Five parallel sampling planes. Shading encodes only the distance prior.
def sample_volume(x0,y0):
    origin=np.array([x0,y0],float)
    ux=np.array([31.,2.7])
    uy=np.array([11.8,-6.95])
    uz=np.array([0.,27.2])
    def project(x,y,z): return origin+ux*x+uy*y+uz*z
    points=[]
    h=1.42
    corners=[(-h,-h),(h,-h),(h,h),(-h,h)]
    for iz in range(-2,3):
        plane=Polygon([project(x,y,iz) for x,y in corners],closed=True,
                      fc=mix(steel,.878 if iz==0 else .942),
                      ec=mix(steel,.32 if iz==0 else .55),
                      lw=.32 if iz==0 else .28,zorder=2,joinstyle='miter')
        plane.set_gid(f'grid-plane-{iz+2}')
        ax.add_patch(plane)
        for iy in (-1,0,1):
            for ix in (-1,0,1):
                p=project(ix,iy,iz)
                G=np.exp(-(ix*ix+iy*iy+(iz/2.)**2))
                points.append((p,G,iz*32,iy*64,ix*64))
    assert len(set((z,y,x) for p,g,z,y,x in points))==45
    assert min(np.linalg.norm(p[0]-q[0]) for j,p in enumerate(points) for q in points[:j])>10
    for p,g,z,y,x in points:
        v=(np.sqrt(g)-np.exp(-1.5))/(1-np.exp(-1.5))
        center=not (x or y or z)
        if center: dot(*p,7.8,'white',steel0,.5,7)
        m=Circle(p,4.7 if center else 3.18+.96*v,fc=mix(steel0,.51*(1-v)),
                 ec='white',lw=.24,zorder=8)
        m.set_gid('sample-z%d-y%d-x%d'%(z,y,x))
        ax.add_patch(m)

# The scan, fixed grid, local attention and fusion share one baseline.
read_y=385
img('u11',14,read_y-79,108,159)
east(128,161,read_y)
sample_volume(227,read_y)
label(68,read_y+122,'Scan',7.6)
label(227,read_y+122,r'$5\,\times\,3\,\times\,3$',8.1)
east(292,314,read_y)
label(319,read_y-47,'K,V',7.43)
block(381,read_y,130,52,'Cross-attn',7.31)
arrow_short(448,read_y,459,read_y)
vec(470,read_y,5,PM,steel,2)
route([(414,196),(414,read_y-29)],steel0,.64)
ax.lines[-1].set_gid('local-query-straight')
label(390,read_y-86,'Q',7.55)
route([(426,148.5),(485,148.5),(485,read_y),(479,read_y)],slate,.56,False)
joint(485,read_y,slate,2.8)
arrow_short(485,read_y,497.5,read_y)

# Fusion retains the original visual streams. Group all three streams
# by step before splitting the memory and fused inputs of the causal head.
topline=98
main_y=219
back_y=446
incol='#50677A'
memory='#627D92'
signal='#20282F'
block(554,read_y,110,54,'Fusion',7.55)
block(559,main_y,134,54,r'Group $i\mapsto t$',7.06)
route([(554,read_y-28),(554,main_y+29)],slate,.59)
route([(627,main_y),(652,main_y)],slate,.59)
# Two-layer shared decoder. Break out the token streams, not the individual heads.
# The decoder input is v_t with positional encoding and causal history.
xq=636
back_y=426
joint(xq,main_y,slate,3.3)
route([(xq,main_y),(xq,back_y),(653,back_y)],slate,.55)
px=670
plus(px,main_y,signal,14.5)
label(px,142,'PE',7.5)
route([(px,162),(px,main_y-17)],incol,.52)
# Observed local/context pairs above the decoder, one selected pair per step.
xcross=946
xstep=1186
ty=96
def token(x,y,w,vals,c=slate,tag=None):
    n=len(vals)
    for j,f in enumerate(vals):
        rect(x-w/2+j*w/n+PAD,y-w/n*.5+PAD,MD,MD,mix(c,f),z=6)
        if tag:ax.patches[-1].set_gid(f'{tag}-{j}')
route([(554,main_y-28),(554,ty),(807,ty)],memory,.51)
for j in range(5):
    x=836+j*55
    for k in range(2):
        tone=[.16,.65,.37,.05,.53,.30][(2*j+k*3)%6]
        rect(x+(k-1)*PM+PAD,ty-MD/2,MD,MD,mix((slate,steel)[k],tone),z=6)
        ax.patches[-1].set_gid(f'observed-{j+1}-stream-{k+1}')
    if j==3:
        rect(x-21,ty-12,42,24,'none',steel0,.52,7)
label(xcross,49,'Visual tokens',7.73)
label(xstep,ty-43,r'$t$',8.65)
route([(1001,ty-13),(1001,74),(xstep,74),(xstep,181)],memory,.51)
route([(815,ty+17),(815,124),(1077,124),(1077,ty+17)],memory,.41,False)
route([(xcross,124),(xcross,181)],memory,.51)
# A continuous PARSeq-style residual spine encloses all three operations.
operator_box(693,149,460,140,'#F3F6F9','#B0BEC9',.38,1)
ax.patches[-1].set_gid('shared-decoder')
def op(x0,x1,s1,s2,k):
    operator_box(x0,main_y-36,x1-x0,72,mix(steel,.827 if k!=2 else .922),'#8298AA',.43,3)
    ax.patches[-1].set_gid('operator-'+str(k))
    if s2:
        label((x0+x1)/2,main_y-14,s1,7.36)
        label((x0+x1)/2,main_y+14,s2,7.36)
    else:label((x0+x1)/2,main_y,s1,7.44)
def res(xa,xb,k):
    wire([(xa,main_y),(xa,273),(xb,273),(xb,main_y+29)],slate,SHAFT_PT,False,z=3)
    ax.lines[-1].set_gid('residual-'+str(k))
    arrow_short(xb,main_y+30,xb,main_y+12)
    joint(xa,main_y,signal,2.6)
    plus(xb,main_y,signal,10.2)
for k,(a,b) in enumerate([(702,847),(865,1029),(1047,1140)]): res(a,b,k+1)
op(713,826,'Masked','self-attn',0)
op(879,1013,'Cross-attn','',1)
op(1059,1121,'FFN','',2)
for a,b in [(686,712),(826,835),(859,878),(1013,1017),(1041,1058),(1121,1128),(1152,1165),(1207,1236)]:
    if b-a>11:arrow_short(a,main_y,b,main_y)
    else:line(a,main_y,b+1,main_y,CONNECTOR,SHAFT_PT,z=5)
label(926,312,r'Decoder $\times\,2$',7.52)
for j,co in enumerate([slate,steel,coal]):
    vec(xstep+(j-1)*PS,main_y,5,PS,co,j)
# Schematic categorical readout. The displayed histories are the unchanged measured ones.
for j,h in enumerate([8,12,6,40,55,17,9]):
    rect(1240+9*j,main_y+27-h,7,h,slate if j==4 else mix(steel,.27),z=5)
line(1237,main_y+28,1304,main_y+28,CONNECTOR,.5,z=6)
txt(1271,152,r'$p_t^h$',8.7)
label(1172,310,'Concat',7.23)
label(1280,310,'Classifier',7.23)
block(732,back_y,154,54,'History attn',7.45)
route([(670,back_y-28),(670,main_y+17)],incol,.56)
route([(1271,330),(1271,back_y),(1195,back_y)],incol,.56)
route([(832,back_y),(812,back_y)],incol,.56)
label(880,362,r'$q_{t+1}^h$',8.62)
label(942,362,r'$=$',8.62)
label(1004,362,r'$E(y_t^h)$',8.62)
label(1075,362,r'$+$',8.62)
label(1146,362,r'$W_p\,p_t^h$',8.62)
for j,dy in enumerate([-PM,0,PM]):
    v=[.12,.67,.3,.48,.05]
    e=np.roll(v,j+1)
    proj=np.asarray([.66,.30,.53,.15,.8])
    token(880,back_y+dy,5*PM,(e+proj)*.5,steel0,f'next-{j}')
    token(1004,back_y+dy,5*PM,e,slate,f'start-embedding-{j}')
    token(1146,back_y+dy,5*PM,proj,steel,f'shared-feedback-{j}')
    if j==1:
        label(942,back_y,r'$=$',8.2)
        label(1075,back_y,r'$+$',8.2)
label(880,485,'Step 2',7.12)
label(1004,485,'Forced starts',7.08)
label(1146,485,r'Shared $p_1$',7.35)

# Weighted identity histories from the same five VerSe validation observations
# as the two prototype heatmaps. Row selection for display only.
# VerSe: 27 starts, five observed steps. For display only, stagger
# histories by their row index. Drop only complete empty spans of the
# retained rows. Each trajectory still has exactly five colored tiles.
n_hist,n_steps=27,5
keep=3
n_display=n_hist+n_steps-1
block=keep+n_steps-1
rows=list(range(keep))+list(range(n_hist-keep,n_hist))
cols=list(range(block))+list(range(n_display-block,n_display))
# Same base and four tint anchors as Visual tokens, with two intermediate tones.
tones=[mix('#344760',f) for f in (.84,.68,.54,.40,.26,.12)]
ranks=np.array(pr['order'])
shade={q:tones[ranks[i]] for i,q in enumerate(rows)}
label(1490,54,'Weighted trajectories',8.43)
xc,yc=1490,219
assert yc==main_y
east(1306,1337,yc)
pitch=PM
gap=31.2
side=MD
def coord(i,n):
    return (1 if i>=n else -1)*(gap/2+pitch*(.5+(i-n if i>=n else n-i-1)))
def tile(x,y,l,c,edge='none',lw=0,z=4):
    cell=Rectangle((x-l/2,y-l/2),l,l,facecolor=c,edgecolor=edge,lw=lw,zorder=z)
    ax.add_patch(cell)
    return cell
tiles=[]
for i,q in enumerate(rows):
    y=yc+coord(i,keep)
    for j,k in enumerate(cols):
        x=xc+coord(j,block)
        t=k-q
        if not 0<=t<n_steps:
            tile(x,y,side,mix('#344760',.946),mix('#344760',.877),.14)
            continue
        if t==0: tile(x,y,side,'white','#252B33',.49)
        tile(x,y,SM if t==0 else side,shade[q],z=5).set_gid(f'trajectory-{q+1}-time-{t+1}')
        tiles.append((q,t))
assert tiles==[(q,t) for q in rows for t in range(n_steps)]
# Three mathematical ellipses only; the central one continues the stagger.
def dots3(x,y,a,b,name):
    for v in (-1,0,1):
        e=Circle((x+v*a,y+v*b),2.15,fc='black',ec='none',zorder=5)
        e.set_gid('ellipsis-'+name+'-'+str(v+1))
        ax.add_patch(e)
dots3(xc,yc+coord(1,keep),8,0,'horizontal')
dots3(xc+coord(3,block),yc,0,8,'vertical')
dots3(xc,yc,6.35,6.35,'diagonal')
half_h=gap/2+keep*pitch+4
for sgn in (-1,1):
    x=xc+sgn*(gap/2+block*pitch+8)
    y1,y2=yc-half_h,yc+half_h
    ax.plot([x-sgn*7,x,x,x-sgn*7],[y1,y1,y2,y2],lw=.5,color=CONNECTOR,solid_capstyle='butt',solid_joinstyle='miter')

# Horizontal staggering has no model dimension. Indicate reading order only.
# H counts starting labels, including the null start.
lc=CONNECTOR
half_w=gap/2+block*pitch+8
left=xc-half_w
right=xc+half_w
ym=yc-half_h-23
label(xc,ym,'Decoding direction',7.22)
line(left,ym,xc-117,ym,lc,SHAFT_PT)
wire([(xc+117,ym),(right,ym)],z=5)
xr=xc+gap/2+block*pitch+31
for a,b in [(yc-half_h,yc-18),(yc+half_h,yc+18)]:
    line(xr,a,xr,b,lc,.43)
    line(xr-5,a,xr+5,a,lc,.43)
txt(xr,yc,r'$H$',8.05)
assert abs(right-left-2*half_w)<1.e-6 and n_display==31
# An ordinal legend uses the actual six swatches assigned to the displayed rows.
label(1432,335,r'Weight $w_h$',7.2)
for j,color in enumerate(tones):
    tile(1517+j*PM,335,MD,color).set_gid('weight-rank-'+str(j+1))
line(1490,358,1490,382,CONNECTOR,SHAFT_PT)
label(1490,406,'Node & edge votes',7.6)
route([(1490,430),(1490,508),(1103,508),(1103,597)])

# B2. The two views use independent reference encoders and prototype banks.
# The feature strips are schematic. The two identity maps below are measured.
from matplotlib.patches import Ellipse
shape_map=LinearSegmentedColormap.from_list('shape_ochre',
    [(0.,'#F8F3ED'),(.08,'#F1E4D1'),(.18,'#EDD1AA'),(.36,'#E2AE72'),(.75,'#B5783B'),(1.,'#904F17')],N=1024)

def array49(x,y,M,c,tag,step=PS,bracket=False):
    nr,nc=M.shape
    left=x-nc*step/2; top=y-nr*step/2
    for i in range(nr):
        for j in range(nc):
            rect(left+j*step+PAD,top+i*step+PAD,step-2*PAD,step-2*PAD,mix(c,M[i,j]),z=6)
            ax.patches[-1].set_gid(f'{tag}-{i}-{j}')
    if bracket:
        for sign in [-1,1]:
            xe=x+sign*(nc*step/2+5)
            wire([(xe-sign*6,top-2),(xe,top-2),(xe,y+nr*step/2+2),(xe-sign*6,y+nr*step/2+2)],slate,.43,False)
    return left,top

def branch49(n,c,lab,image,y):
    yt,yq=y-53,y+51
    # A single level is illustrated in each view. Each group contributes once.
    # Channels in the schematic are tints, not sampled patient embeddings.
    rng=np.random.default_rng(1311+201*n)
    groups=[]
    for j,(xc,num) in enumerate(zip([46,127,208],[3,1,2])):
        base=np.array([[.1,.79,.32,.15],[.62,.47,.12,.25],[.11,.64,.75,.44]])[j]
        if n:base=base[::-1]
        a=np.clip(base[:,None]+rng.uniform(-.20,.20,(4,num)),.025,.83)
        array49(xc,yt,a,c,'train-%d-%d'%(n,j))
        groups.append(a.mean(axis=1))
        # Grouping marks have the same width irrespective of scan count.
        wire([(xc-29,yt+29),(xc-29,yt+35),(xc+29,yt+35),(xc+29,yt+29)],coal,.40,False)
    east(248,283,yt)
    for j,a in enumerate(groups):
        array49(307+36*j,yt,a[:,None],c,'mean-%d-%d'%(n,j))
    east(408,466,yt)
    bank=rng.uniform(.06,.8,(4,6))
    p=np.sum([1-g for g in groups],axis=0)
    bank[:,2]=1-p/np.linalg.norm(p)*1.25
    x0,y0=array49(535,yt,bank,c,'bank-%d'%n,PM,True)
    rect(x0+2*PM-1.5,y0-2,PM+3,4*PM+4,'none',coal,.54,9)
    # Independent 128-D query stream. Only the cosine operation joins the streams.
    if not n:
        img(image,86,yq-36,72,72)
    else:
        pic=Image.open(assets/(image+'.png')).convert('RGB')
        ax.imshow(pic,extent=(86,158,yq+36,yq-36),zorder=2)
    label(36,yq,lab,7.42)
    east(164,190,yq)
    cnn(194,yq,c,27,.605)
    east(304,477,yq)
    array49(535,yq,rng.uniform(.04,.79,(4,5)),c,'query-%d'%n,PM,True)
    route([(592,yq),(672,yq),(672,y+29)])
    label(390,yq-24,'128-D queries',7.35)
    route([(601,yt),(672,yt),(672,y-29)])
    dot(672,y,26,ice,coal,.54,6)
    label(672,y,'cos',7.1)
    east(702,768,y)


label(127,622,'Training groups',7.55)
label(343,622,'Group means',7.55)
label(563,622,'Class prototypes',7.55)
ct_axis,shape_axis=736,951
for n,(image,y,c,lab,M) in enumerate([('u12',ct_axis,ch,'CT',P),('u13',shape_axis,ochre,'Mask',S)]):
    branch49(n,c,lab,image,y)
    prob_x=823.5
    prob_left=prob_x-2.5*PL
    prob_right=prob_x+2.5*PL
    pitch=PL
    for j in range(5):
        for k in range(6):
            xx=prob_left+j*pitch; yy=y-3*pitch+k*pitch
            co=(shades if not n else shape_map)(float(np.sqrt(M[j,k])))
            pch=Rectangle((xx+PAD,yy+PAD),LG,LG,fc=co,
                         ec=mix(c,.70,co[:3]),lw=.16,zorder=6)
            pch.set_gid(f'ref-{n}-detection-{j+1}-class-{k+1}')
            ax.add_patch(pch)
    txt(prob_x,y-3*PL-25,r'$P^{\mathrm{CT}}$' if not n else r'$P^{\mathrm{S}}$',8.35)

# Unnumbered alignment and template schematic. All legal translations on
# the displayed example template are derived, not manually spaced labels.
path=[(0,0),(1,1),(2,3),(4,4)]
ranks=tuple(k for u,k in path)
groups=tuple(u for u,k in path)
edits=np.diff(path,axis=0)
assert edits.tolist()==[[1,1],[1,2],[2,1]]
gap,=set(range(1+ranks[-1])).difference(ranks)
discard,=set(range(1+groups[-1])).difference(groups)
assert (gap,discard)==(2,3)
ys=623+np.arange(5)*70
for lo,hi in [(553,722),(750,937),(965,1031)]:
    line(889,lo,889,hi,gr,.41,(0,(3.8,2.7)),1)
left,right=960,1288
mid=(left+right)/2
for row,head,t1,sym in [(658,'Relative alignment','Skip levels, drop duplicates',r'$r$'),(833,'Absolute identity','Select the starting level',r'$\hat b$')]:
    operator_box(left,row-58,right-left,116,'#FBFCFD','#A6B6C2',.40,1)
    rect(left+1,row-56,right-left-2,56,'#E9EFF4',z=2)
    line(left,row,right,row,'#B6C5D1',.34,z=3)
    line(right-54,row-56,right-54,row,'#B6C5D1',.34,z=3)
    label(mid-27,row-28,head,7.65,True)
    label(right-27,row-28,sym,9.2)
    label(mid,row+28,t1,7.12)
joint(923,ct_axis,CONNECTOR,3.1)
route([(prob_right+5,ct_axis),(923,ct_axis),(923,658),(left-3,658)])
route([(923,ct_axis),(923,833),(left-3,833)])
wire([(prob_right+5,shape_axis),(mid,shape_axis),(mid,894)],coal,.53,True,(0,(3,1.8)),4)
south(mid,719,772)
east(right+3,1340,658)
route([(right+3,833),(1315,833),(1315,958),(1578,958),(1578,938)])
gray_x,color_x=1405,1578
for j,s in enumerate(['T10','T11','T12','L1','L2']):
    label(1674,ys[j],s,7.65,color=ink if j!=2 else '#8798A8')
    label(1479,ys[j],str(j),7.5,color=ink if j!=2 else '#8798A8')
    if j==2:
        for xx in (gray_x,color_x):
            dot(xx,ys[j],9,'white','#8EA1B1',.54,7)
            ax.patches[-1].set_linestyle((0,(2,1.5)))
label(1435,570,'Relative rank',7.6)
label(1605,570,'Identity',7.6)
# Only the projected surface colors and silhouettes are needed.
for j,y in enumerate(ys):
    if j==2:continue
    with np.load(assets/f'render-{j}.npz') as render:
        surf,alpha=render['rgb'],render['alpha']
    h,w=surf.shape[:2]
    scale=min(102/w,61/h);dx=w*scale/2;dy=h*scale/2
    tone=to_rgb(['#4385A1','#376278','#989FA8','#555B94','#88659A'][j])
    for xx in (gray_x,color_x):
        lum=surf[:,:,1:2]
        lit=surf if xx==gray_x else np.array(tone)*lum*1.1+.16*lum**5
        ax.imshow(1-(1-lit.clip(0,1))*alpha,extent=(xx-dx,xx+dx,y+dy,y-dy),zorder=5,interpolation='hanning')
# Verify physical sizes on the actual patches before export.
for shaft,head in arrow_records:
    pt,a0,b0=head.get_xy()[:3]
    assert np.isclose(np.linalg.norm(pt-(a0+b0)/2),HEAD_LENGTH)
    assert np.isclose(np.linalg.norm(a0-b0),HEAD_WIDTH)
    assert shaft.get_linewidth()==SHAFT_PT
print('Uniform arrows:',len(arrow_records),HEAD_LENGTH/10,HEAD_WIDTH/10,SHAFT_PT)
# Check every square cell and flag accidental near-squares.
from collections import Counter
assert len(box_extents)==10
(out/'rounded-boxes.json').write_text(json.dumps(box_extents))
cell_sizes=Counter()
for patch in ax.patches:
    if isinstance(patch,Rectangle):
        sw,sh=patch.get_width(),patch.get_height()
        if 8<=min(sw,sh) and max(sw,sh)<32 and abs(sw-sh)<3:
            assert sw==sh and sw in {SM,MD,LG}, (patch.get_gid(),sw,sh)
            cell_sizes[sw]+=1
assert set(cell_sizes)=={SM,MD,LG}
print("Grid cells by side length",cell_sizes)
fig.canvas.draw();renderer=fig.canvas.get_renderer()
from itertools import combinations
for t in ax.texts:
 b=t.get_window_extent(renderer)
 if b.x0<-1 or b.y0<-1 or b.x1>fig.bbox.width+1 or b.y1>fig.bbox.height+1:print('bounds',t.get_text())
for x,y in combinations(ax.texts,2):
 a,b=[t.get_window_extent(renderer).expanded(.98,.91) for t in [x,y]]
 if a.overlaps(b):print('collision',x.get_text(),y.get_text())
for t in ax.texts:
 bb=t.get_window_extent(renderer).expanded(.94,.75)
 for ln in ax.lines:
  if ln.get_transform().transform_path(ln.get_path()).intersects_bbox(bb,filled=False):print('wire',t.get_text())


# Suppress off-canvas artists in the standalone vector files as well.
panel_view=mpl.transforms.Bbox.from_extents(876,525,1714.5,1045).transformed(ax.transData)
panel_shown=[]
for art in list(ax.texts)+list(ax.images)+list(ax.patches)+list(ax.lines):
    if art.get_visible() and not panel_view.overlaps(art.get_window_extent(renderer)):
        panel_shown.append(art)
        art.set_visible(False)
bdec=mpl.transforms.Bbox.from_bounds(876/254,0,838.5/254,520/254)
mpl.rcParams['svg.fonttype']='path'
fig.savefig(out/'decode.png',dpi=460,bbox_inches=bdec)

fig.savefig(out/'decode-1200dpi.png',dpi=1200,bbox_inches=bdec)
fig.savefig(out/'decode.svg',dpi=400,bbox_inches=bdec)
mpl.rcParams['svg.fonttype']='none'
fig.savefig(out/'decode-editable.svg',dpi=400,bbox_inches=bdec)
for art in panel_shown:art.set_visible(True)
bb2=mpl.transforms.Bbox.from_bounds(0,0,885/254,497/254)
mpl.rcParams['svg.fonttype']='path'
# Exclude the neighboring panels and outgoing connectors from the standalone B2.
v49=mpl.transforms.Bbox.from_extents(0,548,876,1045).transformed(ax.transData)
masked=[]
for a in list(ax.texts)+list(ax.images)+list(ax.patches)+list(ax.lines):
    if a.get_visible() and not v49.overlaps(a.get_window_extent(renderer)):
        a.set_visible(False)
        masked.append(a)
fig.savefig(out/'b2.png',dpi=304,bbox_inches=bb2)
fig.savefig(out/'b2.svg',dpi=400,bbox_inches=bb2)
mpl.rcParams['svg.fonttype']='none'
mpl.rcParams['image.composite_image']=False
fig.savefig(out/'b2-editable.svg',dpi=400,bbox_inches=bb2)
for a in masked:a.set_visible(True)
mpl.rcParams['image.composite_image']=True
mpl.rcParams['svg.fonttype']='path'
bb1=mpl.transforms.Bbox.from_bounds(0,508/254,1714.5/254,545/254)
fig.savefig(out/'b1.png',dpi=216,bbox_inches=bb1)
mpl.rcParams['svg.fonttype']='path'
fig.savefig(out/'b1.svg',dpi=400,bbox_inches=bb1)
mpl.rcParams['svg.fonttype']='none'
mpl.rcParams['image.composite_image']=False
fig.savefig(out/'b1-editable.svg',dpi=400,bbox_inches=bb1)
mpl.rcParams['image.composite_image']=True

for nm,extents in [('method',{}),('upper',{'bbox_inches':mpl.transforms.Bbox.from_bounds(0,1057/254,1714.5/254,253/254)})]:
    if nm=='upper':
        for a in list(ax.get_children()):
            if a not in overview_end:a.remove()
    mpl.rcParams['image.composite_image']=True
    mpl.rcParams['svg.fonttype']='path'
    fig.savefig(out/(nm+'.svg'),dpi=400,**extents)
    if nm=='method':
        raster_extent.remove()
        fig.savefig(out/'method-1200dpi.png',dpi=1200)
        fig.savefig(out/'lower.png',dpi=235,bbox_inches=mpl.transforms.Bbox.from_bounds(0,0,1714.5/254,505/254))
    fig.savefig(out/(nm+'-preview.png'),dpi=235,**extents)
    mpl.rcParams['image.composite_image']=False
    mpl.rcParams['svg.fonttype']='none'
    fig.savefig(out/(nm+'-editable.svg'),dpi=400,**extents)
