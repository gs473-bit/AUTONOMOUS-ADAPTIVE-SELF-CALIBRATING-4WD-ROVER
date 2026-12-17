"""AETHER-X 01 / Rubble Scout R1. CAD fit concept, not a safety rating.
Run with CadQuery: python aether_rubble_scout.py [output-directory] [optional RevG.step]
Axes: mm, +X front; z=0 is nominal ground. No fabricated attachment datums.
"""
from pathlib import Path
import math, sys
import cadquery as cq

OUT=Path(sys.argv[1] if len(sys.argv)>1 else "r1_output")
OUT.mkdir(parents=True, exist_ok=True)

def octagon(x0,x1,h,ch):
    return [(x0+ch,-h),(x1-ch,-h),(x1,-h+ch),(x1,h-ch),
            (x1-ch,h),(x0+ch,h),(x0,h-ch),(x0,-h+ch)]
def loft(sections):
    wires=[cq.Workplane("XY",origin=(0,0,z)).polyline(octagon(a,b,w,c)).close().val()
           for z,a,b,w,c in sections]
    return cq.Solid.makeLoft(wires,True)
def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def cylinder_x(x,y,z,d,l,sign=1):
    return cq.Solid.makeCylinder(d/2,l,cq.Vector(x,y,z),cq.Vector(sign,0,0))

outer=loft([(50,-126,126,79.5,15),(69,-126,126,79.5,15),(96,-108,107,62,14)])
inner=loft([(48,-122.6,122.6,77.1,14),(68.2,-122.6,122.6,77.1,14),(92.5,-106.5,104.9,60.2,12.5)])
enclosure=outer.cut(inner)
# Four open-bottom relief notches clear the Rev G motor CAD.
for x in (-80,80):
    for y0,y1 in [(-81,-73),(73,81)]:
        enclosure=enclosure.cut(box(x-15,x+15,y0,y1,49,57))

# Optical/sensor openings are interface envelopes, not finished mounts.
# Straight +X view: lens and two work lights; side cutouts are flush.
for y,d in [(0,24),(-36,15),(36,15)]:
    enclosure=enclosure.cut(cylinder_x(100,y,80,d,32))
for s in [-1,1]:
    y0,y1=((-81,-68) if s<0 else (68,81))
    enclosure=enclosure.cut(box(-11,45,y0,y1,54,72))
# Rear access window: removable insert/stop and RF ports are a later hardware fit.
enclosure=enclosure.cut(box(-130,-107,-23,23,55,73))
hatchPocket=box(-93,93,-48,48,90,100)
lidCore=box(-92.5,92.5,-47.5,47.5,90,100)
cowl=enclosure.cut(hatchPocket)
lid=enclosure.intersect(lidCore)

# Skid does not project into the wheel envelope. No holes are guessed.
skid=loft([(9,-107,107,69,12),(12,-120,120,71,14)])
# Packaging reserve only: not exported as fabrication geometry.
uno_space=box(53,108,-37,37,67,84)
rev_xy=box(-128,128,-80.5,80.5,12,50)
deck_ref=box(-106,106,-74,74,60,62.4)
wheel_boxes=[box(x-40,x+40,min(82*s,119*s),max(82*s,119*s),0,80)
            for x in [-80,80] for s in [-1,1]]
for name,solid in {"cowl":cowl,"lid":lid,"skid":skid}.items():
    assert solid.isValid() and len(solid.Solids())==1 and solid.Volume()>1,name
    for w in wheel_boxes:
        assert solid.intersect(w).Volume()<1e-5,(name,"wheel keepout")
    bbox=solid.BoundingBox()
    print(f"{name}: valid single solid; {bbox.xlen:.2f} x {bbox.ylen:.2f} x {bbox.zlen:.2f} mm; {solid.Volume()/1000:.2f} cm3")
assert lid.intersect(cowl).Volume()<1e-5
print(f"Uno reserve vs cowl: {uno_space.intersect(cowl).Volume():.1f} mm3; connectors & harness excluded")
assembly=cq.Assembly(name="AETHER-X01_R1_concept")
for name,solid,col in [("Protective_cowl",cowl,cq.Color(0.85,0.36,0.09)),("Service_hatch",lid,cq.Color(0.92,0.46,0.12)),
                       ("Replaceable_skid",skid,cq.Color(0.17,0.21,0.23))]:
    assembly.add(solid,name=name,color=col)
    cq.exporters.export(solid,str(OUT/f"{name}.stl"),tolerance=0.07,angularTolerance=0.15)
assembly.export(str(OUT/"AETHER-X01_R1_Shell.step"),exportType="STEP")
rq=cq.importers.importStep(str(OUT/"AETHER-X01_R1_Shell.step"))
assert len(rq.solids().vals())==3 and all(t.isValid() for t in rq.solids().vals()),"STEP round-trip"
print("STEP round-trip: 3 valid solids")
if len(sys.argv)>2:
    rev=cq.importers.importStep(sys.argv[2]).solids().vals()
    # Pick chassis halves by dimensions and datum, not ambiguous STEP order.
    base=[]
    for s in rev:
        b=s.BoundingBox()
        if abs(b.xlen-128)<.05 and abs(b.ylen-161)<.05 and abs(b.zmin-12)<.05 and abs(b.zmax-50)<.05:
            base.append(s)
    assert len(base)==2,"Rev G chassis halves not identified"
    print("Rev G exact base checks (positive intersection means interference):")
    for n,p in [("cowl",cowl),("skid",skid)]:
        vol=sum(p.intersect(q).Volume() for q in base)
        print(n,round(vol,3),"mm3")
        assert vol<.01
    # Deck plus original clamps and original motor CAD (not a purchased part fit test).
    for i in [4,*range(28,40)]:
        vol=cowl.intersect(rev[i]).Volume()
        assert vol<.01,("retained deck/clamp/motor hit",i,round(vol,3))
    print("Rev G deck, motor clamps and motor bodies: zero nominal cowl interference")
    for m,q in enumerate(base):
        cq.exporters.export(q,str(OUT/f"_rev_g_base_{m}.stl"),tolerance=.18,angularTolerance=.25)
