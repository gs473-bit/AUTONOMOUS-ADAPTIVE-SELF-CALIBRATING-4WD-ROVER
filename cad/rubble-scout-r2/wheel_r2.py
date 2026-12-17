"""AETHER-X 01 R2 Mecanum cartridge prototype; dimensions mm.
Wheel axis is Z. Handing labels A/B denote geometric roller angle, not corner assignment.
Run with CadQuery: python wheel_r2.py OUT_DIRECTORY
"""
import sys, math
from pathlib import Path
from itertools import combinations
import cadquery as cq
V=cq.Vector
OUT=Path(sys.argv[1] if len(sys.argv)>1 else 'wheel_r2')
OUT.mkdir(parents=True,exist_ok=True)
N=9
BARREL_LENGTH=26.0
PITCH_RADIUS=33.0
DIAMETER=80.0
EAR_GAP=27.2
EAR_THICKNESS=4.0
SHAFT_BORE=6.2 # clearance pilot; separate keyed hub/adapter is NOT finalized
AXLE_BORE=3.25
ROLLER_BORE=3.35
TOL=.02
ORIGIN=(0,0,0)

def b(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def c(r,z0,z1,x=0,y=0):
    return cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0))
def vol(a,b):
    return max(0,a.intersect(b).Volume())
def h(s,hand):
    return s.rotate(ORIGIN,(1,0,0),-45*hand).translate((PITCH_RADIUS,0,0))
def rot(s,n):
    return s.rotate(ORIGIN,(0,0,1),n*360/N)
def valid(s):
    assert s.isValid() and len(s.Solids())==1 and s.Volume()>0
def eased_box(x0,x1,y0,y1,z0,z1,r):
    return cq.Workplane(obj=b(x0,x1,y0,y1,z0,z1)).edges().fillet(r).val()
def export(s,name):
    valid(s)
    for ext in ('step','stl'):
        cq.exporters.export(s,str(OUT/(name+'.'+ext)),tolerance=.06,angularTolerance=.15)

def rolling_blank():
    # Determine an axisymmetric barrel profile with its convex sections
    # within the nominal cylindrical rolling envelope. Axle angle is 45°.
    pts=[]
    for i in range(27):
        z=-BARREL_LENGTH/2+i*BARREL_LENGTH/26
        candidates=[]
        for ir in range(500,701):
            r=ir/100
            worst=max(math.hypot(PITCH_RADIUS+r*math.cos(i*math.pi/180),
                                 (z+r*math.sin(i*math.pi/180))/math.sqrt(2)) for i in range(0,360,4))
            if worst <= DIAMETER/2-0.01: candidates.append(r)
        pts.append((max(candidates) if candidates else 4.99,z))
    profile=[(ROLLER_BORE/2,pts[0][1]),*pts,(ROLLER_BORE/2,pts[-1][1])]
    return cq.Workplane('XZ').polyline(profile).close().revolve(360,(0,0),(0,1)).val()

def holder(hand):
    # Two hefty ears with a broad, continuous web on the INBOARD side of the roller.
    # The ring/holder seat is a flat joint held by two fasteners; no fingers bend.
    ears=[]
    for l,u in ((-17.6,-13.6),(13.6,17.6)):
        ears.append(h(eased_box(-8.45,3.35,-4.35,4.35,l,u,.8),hand))
    back=h(eased_box(-8.65,-7.30,-4.8,4.8,-17.6,17.6,.5),hand)
    base=eased_box(18.9,25.6,-6.3,6.3,1,7.0,.6)
    rib=h(eased_box(-11.6,-7.3,-4.35,4.35,-10,10,.8),hand)
    part=base.fuse(back,rib,*ears).clean().cut(c(23.95,-7.1,1)).cut(h(c(AXLE_BORE/2,-23,23),hand))
    for yy in (-4.1,4.1):
        part=part.cut(c(3.4/2,-1,9,19.8,yy))
    part=part.clean()
    valid(part)
    return part

def carrier():
    ring=c(23.75,-7,1)
    ring=ring.cut(c(SHAFT_BORE/2,-8,2))
    for i in range(4):
        a=math.pi/2*i
        ring=ring.cut(c(3.35/2,-8,2,8*math.cos(a),8*math.sin(a)))
    for i in range(N):
        for y in (-4.1,4.1):
            ring=ring.cut(rot(c(3.4/2,-8,2,19.8,y),i))
    return ring.clean()

def fit_coupon(ds,name):
    plate=eased_box(-18,18,-6,6,0,4,.55)
    for i,D in enumerate(ds):
        plate=plate.cut(c(D/2,-1,5,-11+i*11,0))
    export(plate,name)

roll=rolling_blank()
ring=carrier()
export(roll,'R2_Roller_26mm')
export(ring,'R2_Carrier_16PCD_Prototype')
fit_coupon((3.15,3.25,3.35),'R2_Coupon_3p15_3p25_3p35')
fit_coupon((3.25,3.35,3.45),'R2_RollerBoreCoupon_3p25_3p35_3p45')
for hand,key in [(1,'A'),(-1,'B')]:
    ref=holder(hand)
    export(ref,f'R2_{key}_Clevis')
    body=[rot(ref,i) for i in range(N)]
    rollers=[rot(h(roll,hand),i) for i in range(N)]
    # Axle shank + head + nut envelope, graphical; excludes tools.
    shaft=h(c(1.5,-21,21),hand)
    hardware=h(c(2.75,-19.6,-17.62).fuse(c(3.15,17.62,21)),hand)
    axle=[rot(shaft,i) for i in range(N)]
    caps=[rot(hardware,i) for i in range(N)]
    print('hand',key,flush=True)
    for i in range(N):
        for name,vol_ in [('roller/carrier',vol(rollers[i],ring)),('holder/carrier',vol(body[i],ring)),
                          ('axle/holder',vol(axle[i],body[i])),('axle/roller',vol(axle[i],rollers[i])),
                          ('roller/holder',vol(rollers[i],body[i]))]:
            assert vol_ < TOL,(key,i,name,vol_)
        for j in [(i+1)%N,(i-1)%N]:
            for n,a,k,g in [('holder',body,'holder',body),('roller',rollers,'roller',rollers),
                            ('holder',body,'roller',rollers),('hardware',caps,'roller',rollers),
                            ('hardware',caps,'holder',body),('hardware',caps,'hardware',caps),('axle',axle,'holder',body),('axle',axle,'roller',rollers)]:
                ov=vol(a[i],g[j])
                assert ov<TOL,(key,i,j,n,k,ov)
    assembly=cq.Assembly(name=f'AETHER_R2_Wheel_{key}_Prototype')
    assembly.add(ring,name='Common_carrier',color=cq.Color(.18,.22,.25))
    for i in range(N):
        assembly.add(body[i],name=f'Replaceable_clevis_{i+1}',color=cq.Color(.87,.42,.13))
        assembly.add(rollers[i],name=f'Roller_{i+1}',color=cq.Color(.12,.16,.18))
        # Show complete hardware, not part of slicer files.
        assembly.add(axle[i].fuse(caps[i]),name=f'Axle_hardware_envelope_{i+1}',color=cq.Color(.57,.61,.65))
    asm=OUT/f'AETHER_R2_Wheel_{key}_Prototype.step'
    assembly.export(str(asm),exportType='STEP')
    cshape=assembly.toCompound()
    bb=cshape.BoundingBox()
    print('  bounds',*(round(x,2) for x in [bb.xlen,bb.ylen,bb.zlen]),flush=True)
    assert bb.zlen<37.01
    imported=cq.importers.importStep(str(asm)).solids().vals()
    assert len(imported)>=28 and all(s.isValid() for s in imported)
    print(' STEP round-trip',len(imported),'solids',flush=True)
