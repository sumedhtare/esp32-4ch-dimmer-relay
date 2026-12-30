"""Two-part 3D printed box for the mini-2layer-ir dimmer.  Run:  freecad -c box.py   (sizes in mm)
Board coordinates are those of the PCB (x right, y down, seen from the front). Z=0 is the back face of the board."""
import FreeCAD as A, Part, Mesh, MeshPart, os, json, math
V=A.Vector; OUT=os.environ.get("BOX_OUT") or os.path.dirname(os.path.abspath(__file__))
W,H,T=32.7,58.4,1.6          # board
GAP=.4; WALL=2.4             # play around the board, wall thickness
BACK=5.0; FRONT=19.5         # free space behind / in front of the board (supply is 19 mm tall, its pins stick out 3.4 mm)
SEAM=T+3.4                   # joint runs through the middle of the lamp-wire entries
LAP=1.5; FIT=.2              # overlap of the two halves, and its play
WIRE,SW=3.0,2.2              # hole for lamp/mains wires, hole for wall-switch wires
SKIN=.8                      # thin closed "windows" for the two LEDs
zb,zt=-BACK-WALL,T+FRONT+WALL
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,H-y1,z0))
def cyl(x,y,r,z0,z1): return Part.makeCylinder(r,z1-z0,V(x,H-y,z0))
def ring(o,z0,z1): return box(-o,W+o,-o,H+o,z0,z1)
i,o=GAP,GAP+WALL; m=GAP+WALL/2
def rounded(z0,z1):
    b=ring(o,z0,z1); return b.makeFillet(2.0,[e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z)>.9])
# snap tabs: grow up from the base, click into windows in the lid; press the barb through the window to release
TABS=[(side,y) for side in (-1,1) for y in (12.0,53.0)]; TW=9.0; TZ=9.0; BARB=.75; BH=2.2     # width, height of catch, hook depth, hook height
def side(s,a,b,y0,y1,z0,z1):  # block a..b mm outward from the board edge, on the left (-1) or right (1)
    return box(-b,-a,y0,y1,z0,z1) if s<0 else box(W+a,W+b,y0,y1,z0,z1)
def barb(s,y,w):
    a,z=m-FIT/2,SEAM+TZ; X=(lambda d:-d) if s<0 else (lambda d:W+d); Y=H-(y+w/2)
    p=[V(X(a-.3),Y,z),V(X(a+BARB),Y,z),V(X(a+BARB),Y,z+.5),V(X(a),Y,z+BH),V(X(a-.3),Y,z+BH)]
    return Part.Face(Part.makePolygon(p+[p[0]])).extrude(V(0,w,0))
def tab(s,y): return side(s,i,m-FIT/2,y-TW/2,y+TW/2,SEAM-.5,SEAM+TZ+BH+.3).fuse(barb(s,y,TW-3))
def outer(z0,z1): return rounded(z0,z1)
cav=ring(i,-BACK,T+FRONT)
base=outer(zb,SEAM).cut(cav); lid=outer(SEAM,zt).cut(cav)
base=base.fuse(ring(m-FIT/2,SEAM,SEAM+LAP).cut(cav)); lid=lid.cut(ring(m+FIT/2,SEAM,SEAM+LAP+.2).cut(cav))
# board rests on these, clear of every part on the back
e=i+.6    # run into the wall so the parts fuse cleanly
for r in ((-e,2.6,-e,1.2),(31,W+e,-e,3),(-e,1.4,26,32),(31.6,W+e,21.3,24),(-e,2.0,56.4,H+e),(31,W+e,56.4,H+e)): base=base.fuse(box(*r,-BACK-.6,0))
# lid fingers hold it down
j=i-.2; up=SEAM+LAP+.4      # fingers stay 0.2 off the base's inner lip, and join the lid wall above it
for a,b_,c,d in ((-1,2.6,-1,1.2),(32.0,W+1,3.0,6.0),(-1,1.6,46.7,47.8),(31.0,W+1,44.0,47.5)):
    lid=lid.fuse(box(max(a,-j),min(b_,W+j),max(c,-j),d,T+.15,T+FRONT+.6)).fuse(box(a,b_,c,d,up,T+FRONT+.6))
# wire entries, half in each part
holes=[Part.makeCylinder(WIRE/2,WALL+6,V(3.65+5.08*k,-o-3,SEAM),V(0,1,0)) for k in range(6)]
holes+=[Part.makeCylinder(SW/2,WALL+2,V(-o-1,H-(36.6+2.9*k),SEAM),V(1,0,0)) for k in range(4)]
for h in holes: base=base.cut(h); lid=lid.cut(h)
# open the base's lip above each wire, so wires drop in from the top
for k in range(6): x=3.65+5.08*k; base=base.cut(box(x-WIRE/2,x+WIRE/2,H+i-.1,H+o+.1,SEAM,SEAM+LAP+1))
for k in range(4): y=36.6+2.9*k; base=base.cut(box(-o-.1,-i+.1,y-SW/2,y+SW/2,SEAM,SEAM+LAP+1))
for s_,y in TABS:
    base=base.fuse(tab(s_,y))
    lid=lid.cut(side(s_,i-.3,m+FIT/2,y-TW/2-.3,y+TW/2+.3,SEAM-.1,SEAM+TZ+BH+.8))                 # room for the tab in the lid wall
    lid=lid.cut(side(s_,m,o+1,y-(TW-3)/2-.25,y+(TW-3)/2+.25,SEAM+TZ-.15,SEAM+TZ+BH+.2))          # window
lid=lid.cut(cyl(29.87,39.8,3.0,T+FRONT-1,zt-SKIN)); base=base.cut(cyl(30.4,18.9,2.5,zb+SKIN,-BACK+1))
base=base.removeSplitter(); lid=lid.removeSplitter()
# ---- parts as simple blocks, to prove nothing collides
P={"board":box(0,W,0,H,0,T),"supply":box(1.11,31.11,19.1,35.1,T,T+19),"terminals":box(.4,31.9,48.1,58.6,T,T+14.3),"ESP32":box(24.95,31.95,7.1,14.1,T,T+1.1),
 "antenna":box(28.3,31.5,.7,2.3,T,T+1.3),"Q1":box(.5,11.4,2.05,8.55,T,T+2.5),"U1":box(16.3,24.2,2.9,6.5,T,T+2.6),"IR LED":box(27.4,32.2,37.4,42.2,T,T+9),
 "R/C front":box(24.4,31.7,4.2,6.3,T,T+.8),"C37":box(31.4,32.3,14.9,16.7,T,T+.8)}
for n,y in (("Q4",5.3),("Q3",13.4),("Q2",20.7)): P[n]=box(.5,11.4,y-3.25,y+3.25,-2.5,0)
for n,y,h in (("U4",6.7,2.6),("U3",13,2.6),("U2",19.4,2.6),("U14",34.65,2.6),("U13",37.85,2.6),("U12",41.2,2.6),("U11",44.6,2.6)): P[n]=box(16.3,24.9,y-1.8,y+1.8,-h,0)
P["U5"]=box(12.8,24.8,26,31.4,-4,0); P["Q5"]=box(28.5,31.9,41.3,45.1,-1.3,0); P["U7"]=box(28.5,32.5,30.9,34.3,-1.5,0); P["R9/C38"]=box(30.4,32.47,25.27,27.13,-.8,0)
P["Wi-Fi LED"]=box(29.7,31.1,17.6,20.2,-1,0)
for k,x in enumerate((4.11,9.11,25.61,28.11)): P[f"supply pin {k+1}"]=cyl(x,27.1,1.0,-3.6,0)
for k in range(6): P[f"terminal pin {k+1}"]=cyl(3.65+5.08*k,53.4,1.4,-2.5,0)
for k in range(4): P[f"switch joint {k+1}"]=cyl(4.15+3.2*k,37.9,.95,-2,T+2)
bad=[]; mn={}
for q,s in (("base",base),("lid",lid)):
    for n,p in P.items():
        v=s.common(p).Volume
        if v>1e-4: bad.append((q,n,round(v,3)))
        if n!="board": mn[(q,n)]=round(s.distToShape(p)[0],2)
print("RESULT valid",base.isValid(),lid.isValid(),"solids",len(base.Solids),len(lid.Solids),"closed",base.isClosed(),lid.isClosed())
print("RESULT overlap of halves",round(base.common(lid).Volume,4),"collisions",bad)
print("RESULT tightest",sorted((d,k) for k,d in mn.items())[:8])
b=base.fuse(lid).BoundBox; print("RESULT outside",[round(v,1) for v in (b.XLength,b.YLength,b.ZLength)],"body only",round(W+2*o,1),round(H+2*o,1),"plastic cm3",round((base.Volume+lid.Volume)/1000,1))
up1=lid.copy(); up1.translate(V(0,0,1.0)); print("RESULT lid held: overlap if lifted 1 mm",round(up1.common(base).Volume,2),"mm3")
bend=BARB-FIT+.05; near=[]
for s_,y in TABS:
    t=tab(s_,y); t.translate(V(-s_*bend,0,0)); near.append(min((round(t.distToShape(p)[0],2),n) for n,p in P.items() if n!="board"))
print("RESULT tab bends",round(bend,2),"mm, strain %.1f%%"%(150*(m-FIT/2-i)*bend/TZ**2),"space left when bent",near)
flip=lid.copy(); flip.rotate(V(0,0,0),V(1,0,0),180)
def put(s):
    s=s.copy(); bb=s.BoundBox; s.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin)); return s
for n,s in (("base",put(base)),("lid",put(flip))):
    s.exportStep(f"{OUT}/{n}.step"); me=MeshPart.meshFromShape(Shape=s,LinearDeflection=.03,AngularDeflection=.2); me.write(f"{OUT}/{n}.stl")
    print("RESULT mesh",n,me.isSolid(),"nonmanifold",me.hasNonManifolds(),"selfcross",me.hasSelfIntersections(),[round(v,1) for v in (me.BoundBox.XLength,me.BoundBox.YLength,me.BoundBox.ZLength)])
if os.environ.get("BOX_DUMP"):
    d={}
    for n,s in [("base",base),("lid",lid)]+list(P.items()):
        a,t=s.tessellate(.15); d[n]=([tuple(v) for v in a],t)
    json.dump(d,open(os.environ["BOX_DUMP"],"w"))
