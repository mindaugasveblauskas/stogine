"""Pakartotinai atidaryto modelio geometrijos patikra ir medžiagų kiekių eksportas."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import bpy

folder = Path(__file__).resolve().parent
cfg = json.loads((folder / "parametrai.json").read_text())
s = bpy.data.scenes["01 • Stoginė ir sandėliukas"]
frame = bpy.data.scenes["02 • Karkasas ir atraminės jungtys"]
details = bpy.data.scenes["03 • Sandėliuko stogo ir sienų jungtys"]
bpy.context.window.scene = s
bpy.context.view_layer.update()
cols = {int(c.name.split()[1]): c for c in s.collection.children if c.name.startswith("K ")}

def limits(obj):
    points = [obj.matrix_world @ v.co * 1000 for v in obj.data.vertices]
    return [round(f(v[i] for v in points), 2) for i in range(3) for f in (min,max)]

def close(a,b):
    assert len(a) == len(b) and max(abs(x-y) for x,y in zip(a,b)) < .06, (a,b)

def overlaps(a,b):
    return min(min(a[i+1],b[i+1])-max(a[i],b[i]) for i in (0,2,4)) > .1

assert len(details.view_layers) == 5
assert not any("T153" in o.name or "Karkaso zona" in o.name for o in s.objects)
for i in (1,2,3,13,14,15,18,23):
    assert all(frame.objects.get(o.name) == o for o in cols[i].objects)
steel = {o.name.split(" • ")[0]: o for o in cols[13].objects}
wood = {o["atrama"]: o for o in cols[2].objects}
assert set(steel) == set(cfg["kolonos"]["plienas"])
assert set(wood) == set(cfg["kolonos"]["mediena"])
assert {o.name.split(" • ")[0] for o in cols[1].objects} == {"B1", "B4"}
assert len(cols[14].objects) == 2 and cfg["sijos"]["vientisos"]
assert not any("sandūros juosta" in o.name or "sandūros tvirtikliai" in o.name
               for o in cols[23].objects if o.name.startswith(("B2 •", "B3 •")))
b, h = cfg["sijos"]["GL28h_mm"]
slope = cfg["stogas"]["nuolydis"]
z0 = cfg["stogas"]["gegnes_apacia_Y0_mm"]
door_clearance = None
for beam, row, y in zip(sorted(cols[14].objects, key=lambda o: o.name),
                        cfg["sijos"]["eiles"], cfg["stogas"]["atramu_asys_Y_mm"][-2:]):
    assert beam.name.startswith(row)
    assert beam.active_material.name.startswith("GL28h")
    close(limits(beam)[:4], [*cfg["sijos"]["X_mm"], y-b/2, y+b/2])
    points = [beam.matrix_world @ v.co * 1000 for v in beam.data.vertices]
    depths = [z0-slope*p.y-p.z for p in points]
    close([min(depths), max(depths)], [0, h])
    for cap in cols[3].objects:
        a, b_cap, y_min, y_max, _, z_max = limits(cap)
        x_axis = (a+b_cap)/2
        if not (y_min < y < y_max and x_axis in cfg["sniego_patikra"]["siju_atramu_asis_X_mm"][row]):
            continue
        if "Viršutinio mazgo rezervas" in cap.name or "galvutės plokštė" in cap.name:
            close([z_max], [z0-slope*y_min-h])
    if row == "B2":
        door_clearance = round(min(p.z for p in points)-cfg["sienos"]["durys_XZ_mm"][3], 2)
        assert door_clearance > 0
for o in steel.values():
    xa,xb,ya,yb,_,_ = limits(o)
    close([xb-xa,yb-ya],[120,120])
    local = [round(v.co.x*1000,2) for v in o.data.vertices]
    assert 60 in local and 56 in local
    assert len(o.data.polygons) == 80
free = {row:round(limits(steel[b])[0]-limits(steel[a])[1],2)
        for row,a,b in (("B1","F01","F02"),("B4","F10","F11"))}
assert set(free.values()) == {8340}
r = cfg["stogas"]
axes = sorted(o["Asis_X_mm"] for o in cols[15].objects if "Asis_X_mm" in o)
assert axes == r["gegniu_asys_X_mm"]
steps = [b-a for a,b in zip(axes,axes[1:])]
assert steps == [600]*14+[540]
for o in cols[15].objects:
    if "Asis_X_mm" in o:
        x = o["Asis_X_mm"]
        close(limits(o), [x-30,x+30,0,8000,2297,2707])
for o in cols[16].objects:
    a,b,u,v,low,high = limits(o)
    close([low,high],[2707-.03*v,2729-.03*u])
    assert b > a and v > u
close(limits(cols[17].objects[0]),[-80,9000,0,8000,2489,2730.2])
w = cfg["sienos"]
skin = w["plevele_mm"]+w["vertikalus_oro_tarpas_mm"]+w["horizontalus_grebestas_mm"]+w["lentele_mm"][0]
for side,i,outer,sign in (("Priekis",2,5440,1),("Galas",2,8000,-1),
                          ("Kairė",0,0,1),("Dešinė",0,7500,-1)):
    for group, a,b in ((20,-.5,0),(22,-skin,-skin+21)):
        pieces = [o for o in cols[group].objects if o.name.startswith(side+" •")]
        assert pieces
        for o in pieces:
            close(limits(o)[i:i+2],sorted((outer+sign*a,outer+sign*b)))
    assert any(o.name.startswith(side+" •") for o in cols[19].objects)
    for o in cols[21].objects:
        if o.name.startswith(side+" • Vertikalus"):
            close(limits(o)[i:i+2],sorted((outer-sign*.5,outer-sign*25.5)))
        if o.name.startswith(side+" • Horizontalus"):
            close(limits(o)[i:i+2],sorted((outer-sign*25.5,outer-sign*50.5)))
door = [3150,4350,5300,5700,100,2156]
for i in (6,14,18,19,20,21,22):
    for o in cols[i].objects:
        assert not overlaps(door,limits(o)), o.name
ac = [o for o in cols[12].objects if o.name.startswith("AC •") and o.type=="MESH"
      and not o.name.startswith(("AC • Stovo", "AC • Tarpiklis", "AC • Padas"))]
ac_bounds = [(max if i%2 else min)(limits(o)[i] for o in ac) for i in range(6)]
close(ac_bounds,[8380,8780,3430,4490,600,1240])
roof_area = (r["X_mm"][1] - r["X_mm"][0]) * (r["Y_mm"][1] - r["Y_mm"][0]) * 1e-6
report = {
    "ivaziavimo_plotis_mm": free,
    "gegniu_asys_X_mm": axes,
    "gegniu_zingsniai_mm": steps,
    "stogo_atramu_asys_Y_mm": r["atramu_asys_Y_mm"],
    "stogo_plotas_projekcijoje_m2": roof_area,
    "EPDM_plotas_slaitu_be_uzlaidu_m2": round(roof_area*math.hypot(1,r["nuolydis"]),3),
    "stogo_OSB_plotas_projekcijoje_m2": round(sum((b-a)*(d-c)*1e-6
                                             for a,b,c,d,_,_ in map(limits,cols[16].objects)),3),
    "sandeliuko_apdailos_XY_mm": [-skin,7500+skin,5440-skin,8000+skin],
    "tarp_OSB_pavirsiu_mm": [7240-250-30,7770-5680-30],
    "angos_plotis_aukstis_mm": [1200,2056],
    "virs_duru_angos_iki_B2_apacios_mm": door_clearance,
    "sijos_B2_B3_GL28h_mm": [*cfg["sijos"]["GL28h_mm"], cfg["sijos"]["X_mm"][1]],
    "praejimas_nuo_sandeliuko_apdailos_iki_X9000_mm": 9000-7500-skin,
    "tarp_F11_ir_AC_Y_mm": 3430-(2450+60),
    "tarp_AC_ir_F06_2_Y_mm": 5560-60-4490,
    "pastaba": "Tik modelio geometrija. Procentiniai stiprumo ir deformacijų rodikliai neskaičiuoti."
}
materials = defaultdict(lambda: {"objektu":0,"tvirtikliu":0,"eskizo_mase_kg":0.0})
with (folder/"Objektai.csv").open("w",newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["Kolekcija","Objektas","Xmin_mm","Xmax_mm","Ymin_mm","Ymax_mm",
                     "Zmin_mm","Zmax_mm","Medziaga","Registras","Mase_kg","Tvirtikliai"])
    for collection in cols.values():
        for o in collection.objects:
            if o.type != "MESH":
                continue
            key = o.get("Registras")
            mass = o.get("Mase_kg")
            count = o.get("Kiekis",0)
            if key:
                materials[key]["objektu"] += 1
                materials[key]["tvirtikliu"] += count
                materials[key]["eskizo_mase_kg"] += mass or 0
            writer.writerow([collection.name,o.name,*limits(o),
                             o.active_material.name if o.active_material else "",
                             key or "",round(mass,3) if mass else "",count or ""])
for entry in materials.values():
    entry["eskizo_mase_kg"] = round(entry["eskizo_mase_kg"],2) if entry["eskizo_mase_kg"] else None
report["registras"] = dict(sorted(materials.items()))
(folder/"Kiekiai.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print(json.dumps(report,ensure_ascii=False))
