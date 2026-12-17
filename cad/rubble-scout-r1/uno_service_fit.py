"""Nominal Uno Rev3 service envelopes; mm, +X forward. Does not alter either STEP.
Usage: python uno_service_fit.py R1_shell.step RevG.step
"""
import sys
import cadquery as cq

def solid_box(b):
    x0,x1,y0,y1,z0,z1 = b
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))

def shape_volume(a,b):
    return max(0.0,a.intersect(b).Volume())

def top_sweep(b):
    # The union of all translations of this rectangular envelope along +Z.
    return solid_box((*b[:5], 120.0))

def closed():
    return cq.importers.importStep(sys.argv[1]).solids().vals()

def main():
    parts=closed()
    cowl=max(parts,key=lambda s:s.BoundingBox().zlen)
    hatch=max(parts,key=lambda s:s.BoundingBox().zmin)
    rev=cq.importers.importStep(sys.argv[2]).solids().vals()
    # Rev G IDs are tied to the existing known export. Includes battery bridge,
    # tray and pack, deck, drive mounts and motor CAD; excludes old upper shell.
    refs={i:rev[i] for i in (0,1,4,27,*range(28,40),124,125)}
    assert abs(refs[4].BoundingBox().zmax-62.4)<0.02
    assert abs(refs[27].BoundingBox().zmax-71.5)<0.02
    # 53.4 x 68.6 PCB footprint from Arduino. 17.5 mm assembly height,
    # plug plus cable bend volume below, and both layouts are assumptions.
    # A: original nominal location, plug concept faces forward.
    # B: same board turned 180 degrees, shift back 20.5 mm, lift above bridge.
    layouts={
        "A – original reserve": ((53.8,107.2,-34.3,34.3,67,84.5),
                                   (107.2,144.2,12,30,70,86)),
        "B – elevated, USB inward": ((33.3,86.7,-34.3,34.3,73,90.5),
                                     (-3.7,33.3,-30,-12,76,92))}
    results={}
    for name,(pcb,plug) in layouts.items():
        print(name)
        cases={"board parked":solid_box(pcb),"board vertical lift":top_sweep(pcb),
               "plug parked":solid_box(plug),"plug vertical lift":top_sweep(plug)}
        results[name]={}
        for label,v in cases.items():
            h=0 if "lift" in label else shape_volume(v,hatch)
            body=shape_volume(v,cowl)
            old=[(i,round(value,2)) for i,s in refs.items()
                 if (value:=shape_volume(v,s))>.01]
            results[name][label]=(round(body,2),round(h,2),old)
            print(f"  {label:22} fixed shell={body:8.2f}  closed lid={h:7.2f}  retained={old} mm^3")
    assert results["A – original reserve"]["board vertical lift"][0]>0
    assert all(c==(0.,0.,[]) for c in results["B – elevated, USB inward"].values())
    print("B clears checked CAD envelopes only; actual installed board, plug, guides, cameras, and battery access remain open.")
if __name__=="__main__":main()
