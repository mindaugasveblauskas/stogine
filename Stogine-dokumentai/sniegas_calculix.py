"""Parengia CalculiX B32R užduotis iš Stoginės sniego sekcijų modelio."""
import json
import math
from collections import defaultdict
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import sniegas as calc

DEFAULT_CCX = Path("/Applications/FreeCAD.app/Contents/Resources/bin/ccx")
CASES = ("tolygus", "sankaupa")


def make_deck(case, members, supports, g_area, ultimate):
    xyz = {}
    output_nodes = defaultdict(list)
    nodes_for_member = {}
    links = {}
    input_lines = ["*HEADING", "Stogine - vertical snow grillage; N, mm, MPa",
                   "*NODE,NSET=NALL"]
    boundaries, elements, loads = [], [], defaultdict(float)
    expected_force = 0.0

    def get_node(member, station):
        key = member.name, station
        if key in nodes_for_member:
            return nodes_for_member[key]
        x, y = calc.xy_at(member, station)
        node_id = len(xyz) + 1
        nodes_for_member[key] = node_id
        output_nodes[member.name].append(node_id)
        xyz[node_id] = (x, y)
        input_lines.append(f"{node_id},{x*1000:.7f},{y*1000:.7f},0")
        if member.area is None:
            links[x,y] = node_id
            if (x,y) in supports:
                boundaries.append(f"{node_id},3")
        return node_id

    el_id = 0
    for member in members:
        elements.append(f"*ELEMENT,TYPE=B32R,ELSET={member.name}")
        for index, (left,right) in enumerate(zip(member.stations, member.stations[1:])):
            n = max(1, math.ceil((right-left) / .16))
            sec = member.sections[index]
            g = sec.mass * calc.GRAVITY
            s = 0
            if member.area:
                a,b = member.area
                g += g_area * (b-a)
                s = calc.snow_strip(a,b,case)
            line = (calc.SNOW["gamma_G"]*g + calc.SNOW["gamma_S"]*s) if ultimate else g+s
            stations = calc.np.linspace(left,right,n+1)
            for a,b in zip(stations, stations[1:]):
                ids = [get_node(member, t) for t in (a, (a+b)/2, b)]
                el_id += 1
                elements.append(f"{el_id},{ids[0]},{ids[1]},{ids[2]}")
                total = line * (b-a) * 1000
                expected_force += total
                for node_id, weight in zip(ids, (1/6, 2/3, 1/6)):
                    loads[node_id] -= total*weight
        first = nodes_for_member[member.name, member.stations[0]]
        last = nodes_for_member[member.name, member.stations[-1]]
        # Restrain only rigid in-plane motion of each beam. Interior nodes remain free
        # to deform across the section, including the Poisson response.
        lateral, torsion = (2,4) if member.area is None else (1,5)
        boundaries.extend((f"{first},1,2", f"{first},{torsion}", f"{last},{lateral}"))

    input_lines.extend(elements)
    input_lines.extend(["*MATERIAL,NAME=GL28H", "*ELASTIC", f"{calc.SNOW['E_MPa']['GL28h']},0.3",
                        "*MATERIAL,NAME=EQUIVALENT_HE260B", "*ELASTIC",
                        f"{calc.SNOW['E_MPa']['plienas']},0.3"])
    for member in members:
        sec = member.sections[0]
        depth = 2 * sec.I / sec.W
        # The rounded catalogue W is used for reported stresses elsewhere.
        # Here HEB strong-axis inertia is reproduced with a rectangular equivalent.
        if not sec.wood:
            depth = .260
        width = 12 * sec.I / depth**3
        material = "GL28H" if sec.wood else "EQUIVALENT_HE260B"
        transverse = "0,1,0" if member.area is None else "1,0,0"
        input_lines.extend([f"*BEAM SECTION,ELSET={member.name},MATERIAL={material},SECTION=RECT",
                            f"{width * 1000:.8f},{depth * 1000:.8f}", transverse])
    input_lines.extend(["*BOUNDARY", *boundaries])
    # Each rafter has its own rotation at the crossing. Tie only vertical translation.
    for member in members:
        if member.area is not None:
            x = member.xy[0]
            for y in calc.ROWS.values():
                input_lines.extend(("*EQUATION", "2",
                                    f"{nodes_for_member[member.name,y]},3,1,{links[x,y]},3,-1"))
    fixed = [links[xy] for xy in supports]
    input_lines.extend(["*NSET,NSET=SUPPORTS", ",".join(map(str,fixed)),
                        "*STEP", "*STATIC", "*CLOAD"])
    input_lines.extend(f"{node_id},3,{load:.8f}" for node_id,load in sorted(loads.items()) if load)
    input_lines.extend(["*NODE PRINT,NSET=NALL", "U", "*NODE PRINT,NSET=SUPPORTS", "RF",
                        "*NODE FILE,OUTPUT=2D", "U"])
    if ultimate:
        input_lines.extend(["*EL FILE,SECTION FORCES", "S"])
    input_lines.append("*END STEP")
    directly_applied = -sum(loads[node] for node in fixed)
    return "\n".join(input_lines)+"\n", output_nodes, fixed, expected_force, directly_applied


def read_printed_results(file):
    values = {"U": {}, "RF": {}}
    header = re.compile(r"^\s*(displacements|forces)\s+\(")
    field = None
    for line in file.read_text().splitlines():
        match = header.match(line)
        if match:
            field = "U" if match[1] == "displacements" else "RF"
            continue
        columns = line.split()
        if field and len(columns) == 4 and columns[0].isdigit():
            values[field][int(columns[0])] = float(columns[3])
    return values


def read_moments(file):
    values = {}
    active = False
    for line in file.read_text().splitlines():
        if line.startswith(" -4"):
            active = "STRESS" in line
        elif active and line.startswith(" -1") and len(line) >= 73:
            node_id = int(line[3:13])
            # CCX section forces are stored under the stress labels. SYZ is
            # bending about local 1, horizontal in every beam of this model.
            values[node_id] = float(line[61:73]) / 1e6  # N mm -> kN m
        elif active and line.startswith(" -3"):
            break
    return values


def execute(ccx, tmp, name, deck, load, fixed, directly_applied):
    (tmp / f"{name}.inp").write_text(deck)
    process = subprocess.run([str(ccx), "-i", name], cwd=tmp, capture_output=True, text=True)
    if process.returncode or "Job finished" not in process.stdout:
        raise RuntimeError(process.stdout + process.stderr)
    results = read_printed_results(tmp / f"{name}.dat")
    reactions = results["RF"]
    assert set(reactions) == set(fixed), (name, fixed, reactions)
    # RF at a constrained node omits the external force applied at that node.
    balance = sum(reactions.values()) + directly_applied
    assert abs(balance-load) / load < .0001, (name, load, balance)
    return results["U"], balance

def run(ccx, out):
    source = json.loads((calc.FOLDER / "Sniegas.json").read_text())
    effective = json.loads(calc.INPUTS.read_text())
    current = source["modelio_ivestys"]
    for field in ("stogas", "sijos"):
        effective[field] = current[field]
    effective["sniego_patikra"]["siju_atramu_asis_X_mm"] = current["siju_atramu_asis_X_mm"]
    calc.configure(effective)
    members, supports = calc.geometry()
    g_area = source["paklotas_skersiniai_danga_kN_m2"]
    version = subprocess.run([str(ccx), "-v"], capture_output=True, text=True)
    found = re.search(r"Version ([^\s]+)", version.stdout + version.stderr)
    if found is None:
        raise RuntimeError(f"Nepavyko nustatyti CalculiX versijos: {ccx}")
    report = {"sprendiklis": "CalculiX CrunchiX " + found[1], "modelio_parasas": current["modelio_parasas"],
              "scenarijai": {}}
    out.mkdir(parents=True, exist_ok=True)
    for case in calc.SNOW["scenarijai"]:
        name = case["id"]
        assert name in CASES
        deck, nodes, fixed, load, directly_applied = make_deck(case, members, supports, g_area, ultimate=False)
        with tempfile.TemporaryDirectory(prefix="stogine-ccx-") as directory:
            tmp = Path(directory)
            u, balance = execute(ccx, tmp, name, deck, load, fixed, directly_applied)
            maximum = {m: max(abs(u[node]) for node in ids) for m,ids in nodes.items()}
            key = max(maximum, key=maximum.get)
            ultimate = name + "_ULS"
            uls_deck, uls_nodes, uls_fixed, uls_load, uls_direct = make_deck(case, members, supports, g_area, ultimate=True)
            execute(ccx, tmp, ultimate, uls_deck, uls_load, uls_fixed, uls_direct)
            moments = read_moments(tmp / f"{ultimate}.frd")
            wood = [m for m in members if m.sections[0].wood]
            f_md = calc.SNOW["GL28h_fmk_MPa"] * calc.SNOW["GL28h_kmod"] / calc.SNOW["GL28h_gammaM"]
            timber_results = {}
            for m in wood:
                values = [abs(moments[node]) for node in uls_nodes[m.name]]
                moment = max(values)
                stress = moment / m.sections[0].W / 1000
                timber_results[m.name] = {"M_Ed_kNm": round(moment, 3), "sigma_Ed_MPa": round(stress, 3),
                                          "medienos_lenkimo_santykis": round(stress/f_md, 3)}
            report["scenarijai"][name] = {
                "didziausias_poslinkis_mm": round(maximum[key], 3),
                "elementas": key,
                "B2_poslinkis_mm": round(maximum["B2"], 3),
                "B3_galo_poslinkis_mm": round(-u[nodes["B3"][-1]], 3),
                "B4_poslinkis_mm": round(maximum["B4"], 3),
                "apkrova_G_S_kN": round(load / 1000, 3),
                "vertikaliu_reakciju_suma_kN": round(balance/1000, 3),
                "mediniu_elementu_lenkimas_ULS": timber_results,
            }
            for ext in ("inp", "frd"):
                (out / f"{name}.{ext}").write_bytes((tmp / f"{name}.{ext}").read_bytes())
            (out / f"{ultimate}.inp").write_bytes((tmp / f"{ultimate}.inp").read_bytes())
    (out / "rezultatai.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n")
    for case, values in report["scenarijai"].items():
        print(f"{case}: {values['didziausias_poslinkis_mm']:.3f} mm, "
              f"B2 {values['mediniu_elementu_lenkimas_ULS']['B2']['medienos_lenkimo_santykis']:.1%}")


if __name__ == "__main__":
    ccx = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CCX
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else calc.FOLDER / "CalculiX"
    run(ccx.resolve(), out)
