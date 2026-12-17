"""AETHER-X 01: R3 three-piece wheel-body overlay for existing R2 cartridges.
Usage: python wheel_r3_body.py R2_WHEEL_DIRECTORY OUTPUT_DIRECTORY
Wheel axis = Z. mm. Body parts only: carrier, back support, removable outer cap.
"""
import math,sys
from pathlib import Path
import cadquery as cq
V=cq.Vector
R2=Path(sys.argv[1]); OUT=Path(sys.argv[2]); OUT.mkdir(parents=True,exist_ok=True)
O=(0,0,0)
def c(r,z0,z1,x=0,y=0):
    return cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0))
def v(a,b):return max(0.,a.intersect(b).Volume())
def regular(r,n,shift=0.):
    return [(r*math.cos(2*math.pi*i/n+shift),r*math.sin(2*math.pi*i/n+shift)) for i in range(n)]
HUB=regular(8,4)
JOIN=regular(13,3,math.pi/6)
FEET=[]
for i in range(9):
    t=math.tau*i/9
    for yy in (-4.1,4.1):
        FEET.append((19.8*math.cos(t)-yy*math.sin(t),19.8*math.sin(t)+yy*math.cos(t)))
def cut_holes(shape,positions,r,z0,z1):
    for x,y in positions:
        shape=shape.cut(c(r,z0,z1,x,y))
    return shape.clean()
original=cq.importers.importStep(str(R2/'R2_Carrier_16PCD_Prototype.step')).solids().vals()[0]
carrier=original.cut(c(5.55,-7.01,-5.55),c(5.55,-.45,1.01))
carrier=cut_holes(carrier,JOIN,1.7,-8,2)
inner=c(16.5,-11,-7).fuse(c(5.3,-7,-5.75))
inner=inner.cut(c(3.1,-12,-5))
inner=cut_holes(inner,HUB,1.675,-12,-5)
inner=cut_holes(inner,JOIN,1.7,-12,-5)
outer=c(16.5,1,5).fuse(c(5.3,-.25,1))
outer=outer.cut(c(3.1,-1,6))
outer=cut_holes(outer,HUB,1.675,-1,6)
outer=cut_holes(outer,JOIN,1.7,-1,6)
pieces=[('01_R3_Circular_Carrier',carrier,cq.Color(.26,.34,.41)),
        ('02_R3_Inner_Support_Ring',inner,cq.Color(.64,.70,.75)),
        ('03_R3_Removable_Outer_Plate',outer,cq.Color(.94,.46,.12))]
for name,part,col in pieces:
    assert part.isValid() and len(part.Solids())==1 and part.Volume()>0,name
    for ext in ('step','stl'):
        cq.exporters.export(part,str(OUT/f'{name}.{ext}'),tolerance=.06,angularTolerance=.15)
    bb=part.BoundingBox()
    print(name, tuple(round(q,2) for q in (bb.xlen,bb.ylen,bb.zlen)),flush=True)
assembly=cq.Assembly(name='AETHER_R3_Three_Piece_Wheel_Body')
for name,part,col in pieces:assembly.add(part,name=name,color=col)
assembly.export(str(OUT/'AETHER_R3_Three_Piece_Body.step'),exportType='STEP')
for a,b in ((inner,carrier),(outer,carrier),(inner,outer)):
    assert v(a,b)<.01
for x,y in JOIN+HUB:
    g=c(1.5,-12,6,x,y)
    assert all(v(g,p)<.01 for _,p,_ in pieces),('body bolts',x,y)
for x,y in FEET:
    g=c(1.5,-12,1,x,y)
    assert v(g,inner)<.01 and v(g,carrier)<.01
print('Three body components valid; both pilots seat with 0.25 radial and 0.20 axial design allowance; 18 cartridge, 4 hub and 3 body bolt passages aligned.',flush=True)
for hand in ('A','B'):
    old=cq.importers.importStep(str(R2/f'AETHER_R2_Wheel_{hand}_Prototype.step')).solids().vals()
    def base_candidate(s):
        b=s.BoundingBox()
        return abs(b.xlen-47.5)<.01 and abs(b.ylen-47.5)<.01 and abs(b.zmin+7)<.01 and abs(b.zmax-1)<.01
    assert sum(base_candidate(s) for s in old)==1
    rest=[s for s in old if not base_candidate(s)]
    for name,p,_ in pieces:
        for i,q in enumerate(rest):
            assert v(p,q)<.02,('retained geometry overlap',hand,name,i,round(v(p,q),4))
    # A straight +Z lift of the cap, after removing its screws, stays inside
    # a radius-16.5 cylinder. Rollers and holders remain installed.
    sweep=c(16.5,1,30)
    for q in rest:assert v(sweep,q)<.02,('cap removal overlap',hand)
    # The body support and cap stop at R16.5 so each cartridge remains independently serviceable.
    sq=cq.importers.importStep(str(R2/f'R2_{hand}_Clevis.step')).val()
    # R2 axes: one station centered at zero angular index. Check its bare holder's radial service path.
    for dx in (0,0.5,1,2,4,8,12,18):
        moved=sq.translate((dx,0,0))
        for name,part,_ in pieces:assert v(moved,part)<.02,('radial holder extraction',hand,dx,name)
    out=cq.Assembly(name=f'AETHER_R3_Wheel_{hand}_Prototype')
    for name,p,color in pieces:out.add(p,name=name,color=color)
    for i,q in enumerate(rest):
        b=q.BoundingBox()
        color=cq.Color(.85,.37,.10) if q.Volume()>700 else cq.Color(.26,.28,.30)
        out.add(q,name=f'Retained_R2_Station_Component_{i+1:02}',color=color)
    step=OUT/f'AETHER_R3_Wheel_{hand}_Prototype.step'
    out.export(str(step),exportType='STEP')
    b=out.toCompound().BoundingBox()
    assert b.zlen<37.01
    roundtrip=cq.importers.importStep(str(step)).solids().vals()
    assert len(roundtrip)==30 and all(q.isValid() for q in roundtrip)
    print(f'{hand}: 30 valid solids after STEP reimport; modeled dimensions {b.xlen:.2f} × {b.ylen:.2f} × {b.zlen:.2f}. No body/retained geometry intersections; outer cap clear on straight lift; bare holder clear at sampled radial offsets.',flush=True)
