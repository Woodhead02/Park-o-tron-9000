# Park-o-tron 9000 case generator.
# Makes the three STLs in ../stl:  python park_o_tron_case.py ../stl
# Needs:  pip install manifold3d trimesh numpy
#
# Parts (mm; z = 0 is the wall side of the body, +z faces the car):
#   body       round PLA front (80 mm) + sensor pod below it. Printed face down.
#   lens       clear PETG disc, printed IN PLACE with the body (multi-material). It fills the
#              front opening flush with the face and is locked in by the lip plus a 45 degree
#              groove around the seat wall, because PLA and PETG don't stick to each other.
#   back plate covers a US single-gang outlet box. 1/8 in rim keeps it off the wall (clears
#              old-work box ears); screw bosses run the full depth so the screws can't bow it.
#              The body snaps onto it (4 barbs). The Feather and the LED ring mount on it.
# The distance sensor (SparkFun VL53L1X) clips into the pod, aimed 20 degrees below level.
import sys, numpy as np, trimesh
from manifold3d import Manifold, Mesh, CrossSection
SEG=96
OUT = sys.argv[1] if len(sys.argv)>1 else '.'
def cyl(h,r,x=0,y=0,z=0,r2=None): return Manifold.cylinder(h,r,r if r2 is None else r2,SEG).translate([x,y,z])
def box(x0,x1,y0,y1,z0,z1): return Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rbox(x0,x1,y0,y1,z0,z1,r):
    return Manifold.batch_hull([cyl(z1-z0,r,x,y,z0) for x in(x0+r,x1-r) for y in(y0+r,y1-r)])

R_OUT,R_IN=40.0,38.0
D=20.0                           # body depth
CUT=11.0                         # front ring depth (wire space below it)
SEAT_R=35.3                      # lens seat radius
BOX_Y=-7.5
SCREWS=[(0,BOX_Y+41.65),(0,BOX_Y-41.65)]   # outlet box screws, 83.3 mm apart

# LED ring: held against the back of the lens by 4 posts on the back plate
RING_BACK = D-1.5-7.0-0.7-1.6-0.5        # ~ back face of the ring PCB
RING_R0, RING_R1 = 26.25, 33.0

# ---------------- BODY ----------------
# Front ring: lip + lens seat, drawn as one revolved (r, z) profile.
#   outer wall r40 with a 2 mm round on the front edge, lip inner edge r33.3 with a small round,
#   lens seat r35.3 from the lip back to z 13.2, then the r38 inner wall of the body.
def arc(cx,cz,r,a0,a1,n=10):
    return [(cx+r*np.cos(np.radians(a)),cz+r*np.sin(np.radians(a))) for a in np.linspace(a0,a1,n)]
prof=[(33.3,D-1.4),(SEAT_R,D-1.4),(SEAT_R,13.2),(R_IN,13.2),(R_IN,0),(R_OUT,0),(R_OUT,D-2.0)]
prof+=arc(R_OUT-2.0,D-2.0,2.0,0,90)[1:]
prof+=[(34.0,D)]
prof+=arc(34.0,D-0.7,0.7,90,180)[1:]
body=Manifold.revolve(CrossSection([prof]),SEG)
PX=17.0; YC=-60.0
PB=YC-12.7-0.3-2.0
FRONT_GAP=5.0                     # sensor side of the board to the front wall (JST SH is 2.95 tall)
FACE=D-2.0
BOARD_BACK=FACE-FRONT_GAP-1.6
BH=12.7+0.25                       # board half size + clearance (board 25.4 mm square)
# SENSOR POD: the sensor kit (window wall, standoffs,
# snap fingers) is built flat ("local" frame: board parallel to the wall at y=YC,
# window outer face at z=D), then rotated TILT deg about x around the window centre and moved to
# (WIN_Y, WIN_Z). The board leans back 20 deg (top edge forward) inside the pod. The pod's front stays
# FLAT (prints on the bed with the lens); the window is a tilted tunnel through the wedge in front of
# the board, flared for the 27 deg field of view. The pod is open behind (board pushes in from the back).
TILT=20.0
WIN_Y,WIN_Z=-60.0,15.0
def place(m): return m.translate([0,-YC,-D]).rotate([TILT,0,0]).translate([0,WIN_Y,WIN_Z])
W=2.0                                    # wall
KY=BH+W                                   # kit half size (board + clearance + wall)
B_out=place(box(-PX,PX,YC-KY,YC+KY,BOARD_BACK-1.0,D))
B_in =place(box(-PX+W,PX-W,YC-KY+W,YC+KY-W,BOARD_BACK-3.0,FACE))
lo=B_out.bounding_box()[1]-0.0            # lowest y of the chin
A_out=box(-PX,PX,-41.5,-41.0,0,D)
A_in =box(-PX+W,PX-W,-41.5,-41.0,-1,D-CUT-0.3)
back_out=box(-PX,PX,lo,-41.0,0,0.5); back_in=box(-PX+W,PX-W,lo+W,-41.0,-1,0.5)
pod_out=box(-PX,PX,min(PB,lo),-30,0,D)
pod_in =Manifold.batch_hull([A_in,B_in,back_in]) + box(-13.2,13.2,-42,-30,-1,D-CUT-0.3)
body = body + (pod_out - cyl(D+1,R_IN,z=-0.5)) - pod_in
body -= box(-5.0,5.0,-42,-36.8,-0.5,15.4)             # cable path under the lens seat
FOV=np.tan(np.radians(15.0))
body -= place(Manifold.hull(Manifold.cube([11,11,0.1],True).translate([0,YC,FACE-0.05]) + Manifold.cube([11+2*14*FOV,11+2*14*FOV,0.1],True).translate([0,YC,FACE+14])))
kit_add = Manifold()
for sx in(-1,1):
    for sy in(-1,1):
        kit_add += box(-1.5,1.5,-1.5,1.5,FACE-FRONT_GAP,FACE+0.01).translate([sx*11.2,YC+sy*11.2,0])
# SNAP FINGERS off the window wall on the left/right board edges; hooks catch the board's back face.
FT,HOOK,PLAY=1.0,0.6,0.1
ZC=BOARD_BACK-PLAY
for sx in(-1,1):
    for dy in(-9.5,9.5):
        prof=[(BH+FT,ZC-1.6),(BH+FT,FACE+0.01),(BH,FACE+0.01),(BH,ZC),(12.7-HOOK,ZC),(12.7-HOOK,ZC-0.3),(BH,ZC-1.6)]
        f=Manifold.extrude(CrossSection([prof]),4.0).translate([0,0,-2.0]).rotate([90,0,0])
        if sx<0: f=f.mirror([1,0,0])
        kit_add += f.translate([0,YC+dy,0])
body += place(kit_add)
PB=min(PB,lo)
print("chin: y %.1f..  z %.1f..%.1f"%(lo,B_out.bounding_box()[2],B_out.bounding_box()[5]))

# ---------------- LENS (printed in place) ----------------
LENS_BACK=13.3                     # back face of the lens
LED_R0,LED_R1,LED_Z=25.5,33.5,14.3 # LED groove in the lens back
CTR_R,CTR_Z=23.0,16.0              # thin the clear centre to 4 mm (saves PETG, nothing behind it)
LOCK_D=1.4                         # interlock groove depth into the seat wall (r 35.2)
lock=Manifold.revolve(CrossSection([[(SEAT_R-0.2,14.0),(SEAT_R+LOCK_D,15.4),(SEAT_R+LOCK_D,16.2),(SEAT_R-0.2,17.6)]]),SEG)
lock-=box(-8,8,-50,-30,0,D)        # keep clear of the top cable channel under the lens seat
body-=lock
lens=cyl(D-LENS_BACK,SEAT_R+LOCK_D+0.5,z=LENS_BACK) - body - box(-8,8,-50,-SEAT_R-LOCK_D,0,D)
lens-=cyl(LED_Z-LENS_BACK+0.01,LED_R1,z=LENS_BACK-0.01)-cyl(2,LED_R0,z=LENS_BACK-0.5)
lens-=cyl(CTR_Z-LENS_BACK+0.01,CTR_R,z=LENS_BACK-0.01)

# snap groove
SNAP_ANG=[0,60,120,180]
G0,G1=3.3,5.0
body -= cyl(G1-G0,R_IN+0.7,z=G0) - box(-60,60,-60,-30,0,10)

# ---------------- BACK PLATE ----------------
BT=4.0
GROW=6.35                          # 1/4 in bigger all round
STAND=3.175                        # 1/8 in off the wall
RIM=4.0                            # rim width
BOSS_R=6.0                         # solid screw bosses, full rim depth
def outl(off,h,z):
    return Manifold.hull(cyl(h,50.0+GROW+off,z=z) + rbox(-33-GROW-off,33+GROW+off,PB-1-GROW-off,0,z,z+h,8))
back = outl(0,BT+STAND,-BT-STAND)
pocket = outl(-RIM,STAND+0.01,-BT-STAND-0.01)
for (x,y) in SCREWS: pocket -= cyl(STAND+1,BOSS_R,x,y,z=-BT-STAND-0.5)
back -= pocket
PLUG_H=6.0
plug = cyl(PLUG_H,R_IN-0.25) - cyl(PLUG_H+1,R_IN-2.75,z=-0.5)
plug -= box(-14,14,-45,-30,-1,10)
for a in SNAP_ANG:
    slits = box(R_IN-4,R_IN+1,-6.0,-5.0,1.0,PLUG_H+1) + box(R_IN-4,R_IN+1,5.0,6.0,1.0,PLUG_H+1)
    thin  = box(R_IN-4,R_IN-0.25-1.6,-5.0,5.0,1.0,PLUG_H+1)
    plug -= (slits+thin).rotate([0,0,a])
    prof = [(R_IN-0.3,3.0),(R_IN+0.5,3.5),(R_IN+0.5,4.2),(R_IN-0.3,PLUG_H),(R_IN-1.0,PLUG_H),(R_IN-1.0,3.0)]
    barb = Manifold.extrude(CrossSection([prof]),10.0).translate([0,0,-5.0]).rotate([90,0,0]).rotate([0,0,a])
    plug += barb
back += plug
# ring support posts (4), just short of the ring so they hold it against the lens
for a in (35,145,215,325):
    x,y=29.6*np.cos(np.radians(a)),29.6*np.sin(np.radians(a))
    back += cyl(RING_BACK-0.2,3.0,x,y)          # plain 6 mm cylinder, prints without supports
# Feather: vertical, centred, USB-C pointing DOWN; low posts (flat back, wires on the front)
FX,FY=0.0,4.0
for sx in(-1,1):
    for sy in(-1,1):
        x,y=FX+sx*8.89,FY+sy*22.86
        back += cyl(2.0,2.6,x,y) - cyl(4,1.05,x,y,z=0.3)
# USB cable pass-through, under the Feather's port, hidden behind the body
back -= rbox(-7,7,-34,-24,-BT-STAND-1,6,3)
# box screws, countersunk from the inside
for (x,y) in SCREWS:
    back -= cyl(BT+STAND+2,1.9,x,y,z=-BT-STAND-1)
    back -= Manifold.cylinder(2.21,1.9,4.0,SEG).translate([x,y,-2.2])
    back -= cyl(6,4.0,x,y,z=0)

def save(m,name,flip=False):
    mm=m.to_mesh(); t=trimesh.Trimesh(mm.vert_properties[:,:3],mm.tri_verts)
    if flip: t.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
    t.apply_translation([0,0,-t.bounds[0][2]])
    t.export(f"{OUT}/{name}"); print(name,t.is_watertight,np.round(t.extents,1))
print("ring back z=%.1f, board back z=%.1f"%(RING_BACK,BOARD_BACK))
def save2(parts,flip=True):   # body + lens share one frame so they drop in as one multi-part object
    ms=[]
    for m,name in parts:
        mm=m.to_mesh(); t=trimesh.Trimesh(mm.vert_properties[:,:3],mm.tri_verts)
        if flip: t.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
        ms.append((t,name))
    z0=min(t.bounds[0][2] for t,_ in ms)
    for t,name in ms:
        t.apply_translation([0,0,-z0]); t.export(f"{OUT}/{name}")
        print(name,t.is_watertight,np.round(t.extents,1),"vol %.1f cm3"%(t.volume/1000))
save2([(body,"park-o-tron-body.stl"),(lens,"park-o-tron-lens.stl")])
save(back,"park-o-tron-back-plate.stl")
