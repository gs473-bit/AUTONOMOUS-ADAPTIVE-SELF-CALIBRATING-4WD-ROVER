"""AETHER-X 01 Rubble Scout R2. Millimetres, +X front, +Z up.
Run: python aether_rubble_scout_r2.py OUT ORIGINAL_RevG.step
CAD fit concept only. Do not interpret positive CAD clearance as as-built signoff.
"""
from pathlib import Path
import json, math, sys
import cadquery as cq

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
REV = Path(sys.argv[2])
TOL = .015
def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def cylinder(x,y,z,d,h,axis=(0,0,1)):
    return cq.Solid.makeCylinder(d/2,h,cq.Vector(x,y,z),cq.Vector(*axis))
def octagon(x0,x1,h,ch):
    return [(x0+ch,-h),(x1-ch,-h),(x1,-h+ch),(x1,h-ch),(x1-ch,h),(x0+ch,h),(x0,h-ch),(x0,-h+ch)]
def loft(sections):
    lines=[cq.Workplane("XY",origin=(0,0,z)).polyline(octagon(a,b,w,c)).close().val() for z,a,b,w,c in sections]
    return cq.Solid.makeLoft(lines,True)
def overlap(a,b):
    return max(0.,a.intersect(b).Volume())
def require_clear(name,a,b):
    v=overlap(a,b)
    assert v<TOL,(name,round(v,4))
    return v
def bounds(s):
    b=s.BoundingBox()
    return [round(x,4) for x in (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]
def full_lift(b):
    return box(*b[:5],130.)
def solid_info(s):
    b=s.BoundingBox()
    return {"bbox_mm":bounds(s),"dimensions_mm":[round(b.xlen,3),round(b.ylen,3),round(b.zlen,3)],
            "volume_cm3":round(s.Volume()/1000,3)}

# R1 base and apertures preserved; only the upper roof section rises +8 mm.
ROOF, CEILING = 104.,100.5
outer=loft([(50,-126,126,79.5,15),(69,-126,126,79.5,15),(ROOF,-108,107,62,14)])
inner=loft([(48,-122.6,122.6,77.1,14),(68.2,-122.6,122.6,77.1,14),(CEILING,-106.5,104.9,60.2,12.5)])
enclosure=outer.cut(inner)
for x in (-80,80):
    for y0,y1 in [(-81,-73),(73,81)]:
        enclosure=enclosure.cut(box(x-15,x+15,y0,y1,49,57))
for y,d in [(0,24),(-36,15),(36,15)]:
    enclosure=enclosure.cut(cylinder(100,y,80,d,32,(1,0,0)))
for y0,y1 in [(-81,-68),(68,81)]:
    enclosure=enclosure.cut(box(-11,45,y0,y1,54,72))
enclosure=enclosure.cut(box(-130,-107,-23,23,55,73))

cowl=enclosure.cut(box(-93,93,-48,48,98,110))
lid=enclosure.intersect(box(-92.5,92.5,-47.5,47.5,98,110))
skid=loft([(9,-107,107,69,12),(12,-120,120,71,14)])

# Cowl screw ears over the original Rev G shell bores. Vertical OD 8.6
# straight tool keep-outs open through the tapered roof outside the hatch.
shell_mount_xy=[(x,y) for x in (-116.,116.) for y in (-45.,45.)]
for x,y in shell_mount_xy:
    xa,xb=(-125.6,-109.5) if x<0 else (109.5,125.6)
    cowl=cowl.fuse(box(xa,xb,y-5.5,y+5.5,50,54)).clean()
for x,y in shell_mount_xy:
    cowl=cowl.cut(cylinder(x,y,49.,3.4,7))
    cowl=cowl.cut(cylinder(x,y,54.,8.6,56))

# Two nose adapter lands (camera/light bracket remains bespoke). The
# horizontal pilot pockets open into the cabin and stop well inside the shell.
# Their x location deliberately leaves the proposed Uno and inward plug clear.
camera_mount_yz=[(-18.,77.),(18.,77.)]
for y,z in camera_mount_yz:
    land=box(107.,125.0,y-3.7,y+3.7,z-3.7,z+3.7).intersect(outer)
    cowl=cowl.fuse(land).clean()
    cowl=cowl.cut(cylinder(106.7,y,z,2.6,7.,(1,0,0)))

# Four integral hatch ledges. The 0.1 mm nominal gasket/contact gap is
# intentional; latching/fasteners and any seal are not certified by CAD.
lid_mount_xy=[(x,y) for x in (-69.,69.) for y in (-45.,45.)]
for x,y in lid_mount_xy:
    ya,yb=(-54.,-41.) if y<0 else (41.,54.)
    stem_a,stem_b=(-54.,-48.) if y<0 else (48.,54.)
    ledge=box(x-5.5,x+5.5,ya,yb,97.6,100.4).fuse(
        box(x-5.5,x+5.5,stem_a,stem_b,100.25,102.0)).clean()
    cowl=cowl.fuse(ledge).clean()
for x,y in lid_mount_xy:
    cowl=cowl.cut(cylinder(x,y,97.0,3.4,4))
    lid=lid.cut(cylinder(x,y,99.5,3.4,6))
# Ignore unmated prototype clearance only; do not imply a gasket is present.

# Correct Uno R3 orientation: official long dimension 68.6 along X;
# USB at rear edge (negative X), rotated from R1 packaging reserve.
BX,BY,BOARD_Z=18.1,26.7,79.0
board_b=(BX,BX+68.6,-BY,BY,BOARD_Z,96.5)
# Inward USB-B plug and cable allowance (placeholder from nominal envelope,
# not a claim that this particular cable has a 37 mm bend length).
plug_b=(BX-37.,BX,6.,24.,81.,97.5)
deck_z,plate_bottom,plate_top=62.4,73.6,76.
anchor_xy=[(12.,-36.),(0.,36.),(84.,-36.),(84.,12.)]
# Datum from official drawing: +x from USB edge and -y from top PCB edge.
# Use three explicitly dimensioned, noncollinear holes of the four.
board_x_y=[(BX+u,BY-v) for u,v in [(15.24,2.54),(66.04,17.78),(66.04,45.72)]]

# One-piece raised tray. Feet on existing deck holes; integral upper bosses
# leave an air gap under the PCB. Mid-span lightening windows avoid routings.
tray=box(-5,91.,-40.3,40.3,plate_bottom,plate_top)
for x0,x1,y0,y1 in [(6,25,-30,-8),(6,25,7,28),(39,68,-29,-9),(39,68,10,29)]:
    tray=tray.cut(box(x0,x1,y0,y1,plate_bottom-1.,plate_top+1.))
for x,y in anchor_xy:
    diameter=7.6 if (x,y)==(12.,-36.) else 8.4
    tray=tray.fuse(cylinder(x,y,deck_z,diameter,plate_bottom-deck_z+.2)).clean()
for x,y in board_x_y:
    tray=tray.fuse(cylinder(x,y,plate_top-.2,6.6,BOARD_Z-plate_top+.2)).clean()
for x,y in anchor_xy:
    tray=tray.cut(cylinder(x,y,deck_z-.5,3.4,plate_top-deck_z+1))
for x,y in board_x_y:
    # Ø2.6 provisional pilot stops 0.6 mm above the underside of plate.
    tray=tray.cut(cylinder(x,y,plate_bottom+.6,2.6,BOARD_Z-plate_bottom))

parts={"R2_Protective_Cowl":cowl,"R2_Service_Hatch":lid,"R2_Replaceable_Skid":skid,"R2_Uno_Tray":tray}
for n,s in parts.items():
    assert s.isValid() and len(s.Solids())==1 and s.Volume()>1,(n,"invalid/disjoint",s.isValid(),[(bounds(q),q.Volume()) for q in s.Solids()])
    print(n,solid_info(s),flush=True)
for name,a,b in [("cowl-lid",cowl,lid),("tray-cowl",tray,cowl),("tray-lid",tray,lid)]:
    require_clear(name,a,b)

wheel_boxes=[box(x-40,x+40,min(82*s,119*s),max(82*s,119*s),0,80) for x in (-80,80) for s in (-1,1)]
for n,p in parts.items():
    for i,w in enumerate(wheel_boxes):
        require_clear((n,"nominal 80 mm wheel keepout",i),p,w)

rev=cq.importers.importStep(str(REV)).solids().vals()
assert len(rev)>125,"not the expected Rev G assembly"
assert abs(rev[4].BoundingBox().zmax-deck_z)<.02 and abs(rev[27].BoundingBox().zmax-71.5)<.02
for i in (0,1):
    assert abs(rev[i].BoundingBox().zmax-50)<.025 and abs(rev[i].BoundingBox().ylen-161)<.025
# Main retained structure (not old shells/electronics mounting proxies;
# experimentally compare actual payload, camera mount and harness).
ref_indices=[0,1,4,5,6,7,8,9,10,11,12,19,27,*range(28,40),124,125]
for n,p in parts.items():
    for i in ref_indices:
        require_clear((n,"retained exact Rev G",i),p,rev[i])

# Confirm selected CAD deck/chassis bore voids at the intended alignment.
for x,y in anchor_xy:
    require_clear(("anchor CAD hole",x,y),cylinder(x,y,60.02,3.10,2.36),rev[4])
for x,y in shell_mount_xy:
    p=cylinder(x,y,46.,3.2,3.98)
    for i in (0,1):
        require_clear(("shell mount CAD hole",i,x,y),p,rev[i])
    require_clear(("straight screwdriver clearance",x,y),cylinder(x,y,54.02,8.3,55.),cowl)

service_checks={}
for name,b in (("Uno PCB/components",board_b),("USB-B plug + bend",plug_b),
               ("Uno tray",tuple([*bounds(tray)[:5],bounds(tray)[5]]))):
    parked=box(*b) if name!="Uno tray" else tray
    sweep=full_lift(b)
    for vis,v in (("parked",parked),("vertical",sweep)):
        cuts={"fixed cowl":require_clear((name,vis,"fixed cowl"),v,cowl)}
        if vis=="parked":
            cuts["closed hatch"]=require_clear((name,vis,"closed hatch"),v,lid)
            if name!="Uno tray":
                cuts["tray"]=require_clear((name,vis,"tray"),v,tray)
        if name!="Uno tray":
            for i in ref_indices:
                cuts[str(i)]=require_clear((name,vis,"retained Rev G",i),v,rev[i])
        service_checks[name+" "+vis]={k:round(val,6) for k,val in cuts.items() if k in ("fixed cowl","closed hatch","tray")}
print("Rev G base/deck/drive/bridge/battery CAD checks and all R1 nominal wheel keepouts pass.",flush=True)
print("Nominal PCB, cable and tray pass fixed-cowl vertical removal checks with hatch removed.",flush=True)
print("Closed clearances: PCB 4.0 mm and plug reserve 3.0 mm under inner roof, before physical tolerance.",flush=True)
print("Other payload checks (not certified as retained):",flush=True)
optional_payload={}
for i in (15,20,21,22,23,24,25,26):
    optional_payload[str(i)]={}
    for name,s in {"cowl":cowl,"tray":tray,"board reserve":box(*board_b),"USB reserve":box(*plug_b)}.items():
        v=overlap(s,rev[i]);optional_payload[str(i)][name]=round(v,4)
    print(i,optional_payload[str(i)],flush=True)

# Export only real proposed parts as shell STEP/STL; service envelopes separate.
assembly=cq.Assembly(name="AETHER_X01_R2_Shell_concept")
colors=[cq.Color(.90,.38,.10),cq.Color(.97,.47,.14),cq.Color(.18,.22,.26),cq.Color(.13,.48,.53)]
for (n,s),clr in zip(parts.items(),colors):
    assembly.add(s,name=n,color=clr)
    cq.exporters.export(s,str(OUT/(n+".stl")),tolerance=.06,angularTolerance=.13)
assembly.export(str(OUT/"AETHER-X01_R2_Shell.step"),exportType="STEP")
roundtrip=cq.importers.importStep(str(OUT/"AETHER-X01_R2_Shell.step")).solids().vals()
assert len(roundtrip)==4 and all(s.isValid() for s in roundtrip)
assert abs(sum(p.Volume() for p in parts.values())-sum(p.Volume() for p in roundtrip))<.05
print("Shell STEP round trip: four valid solids, same total volume.",flush=True)
fit=cq.Assembly(name="R2_shell_with_nominal_service_envelopes_not_for_printing")
for (n,s),clr in zip(parts.items(),colors):
    if n!="R2_Service_Hatch":
        fit.add(s,name=n,color=clr)
fit.add(box(*board_b),name="Uno_PCB_and_Components_keepout",color=cq.Color(.24,.80,.67))
fit.add(box(*plug_b),name="USB_B_Cable_Keepout_Provisional",color=cq.Color(.71,.51,.92))
fit.add(rev[4],name="RevG_Deck_Reference",color=cq.Color(.60,.64,.69))
fit.add(rev[27],name="RevG_Battery_Bridge_Reference",color=cq.Color(.62,.55,.51))
fit.add(rev[0],name="RevG_Chassis_Front_Reference",color=cq.Color(.32,.35,.40))
fit.add(rev[1],name="RevG_Chassis_Rear_Reference",color=cq.Color(.32,.35,.40))
fit.export(str(OUT/"AETHER-X01_R2_Service_Fit.step"),exportType="STEP")
checks={"parts":{n:solid_info(s) for n,s in parts.items()},"roof_z_mm":ROOF,"inner_ceiling_z_mm":CEILING,
        "camera_adapter_mount_yz_mm":camera_mount_yz,"cowl_base_mount_xy_mm":shell_mount_xy,"hatch_mount_xy_mm":lid_mount_xy,
        "uno_tray_deck_anchor_xy_mm":anchor_xy,"uno_tray_board_anchor_xy_mm":board_x_y,
        "pcb_envelope_mm":board_b,"usb_envelope_mm":plug_b,"planned_board_to_ceiling_mm":4.,
        "planned_usb_to_ceiling_mm":3.,"service_checks_mm3":service_checks,
        "retained_exact_revg_indices": ref_indices,"optional_revg_payload_overlap_mm3":optional_payload,
        "roundtrip_solids":4,"overlap_threshold_mm3":TOL}
(OUT/"r2_shell_check.json").write_text(json.dumps(checks,indent=2)+"\n")
