"""Dabartinės stoginės vertikalus sijų modelis ir Blender peržiūra."""
import json
from pathlib import Path
from typing import NamedTuple

import numpy as np

FOLDER = Path(__file__).resolve().parent
INPUTS = FOLDER / "parametrai.json"


def configure(config):
    global CONFIG, SNOW, ROOF, ROWS, X_MIN, X_MAX, Y_MIN, Y_MAX, RAFTERS, STRIP_EDGES
    CONFIG = config
    SNOW = CONFIG["sniego_patikra"]
    ROOF = CONFIG["stogas"]
    ROWS = dict(zip(("B1", "B4", "B2", "B3"), np.array(ROOF["atramu_asys_Y_mm"]) / 1000))
    X_MIN, X_MAX = np.array(ROOF["X_mm"]) / 1000
    Y_MIN, Y_MAX = np.array(ROOF["Y_mm"]) / 1000
    RAFTERS = np.array(ROOF["gegniu_asys_X_mm"]) / 1000
    STRIP_EDGES = [X_MIN, *((RAFTERS[:-1] + RAFTERS[1:]) / 2), X_MAX]


configure(json.loads(INPUTS.read_text()))
GRAVITY = 9.81 / 1000  # kN/kg


class Section(NamedTuple):
    E: float
    I: float
    W: float
    mass: float
    wood: bool


def timber(b, h):
    density = CONFIG["skaiciavimui"]["tankio_prielaidos_kg_m3"]["GL28h"]
    return Section(SNOW["E_MPa"]["GL28h"] * 1000, b * h**3 / 12,
                   b * h**2 / 6, density * b * h, True)


class Member(NamedTuple):
    name: str
    xy: tuple
    stations: list
    sections: list
    area: tuple | None


def geometry():
    steel_E = SNOW["E_MPa"]["plienas"] * 1000
    he = SNOW["B1_B4_HE260B"]
    heb = Section(steel_E, he["I_cm4"] * 1e-8, he["W_cm3"] * 1e-6, he["kg_m"], False)
    settings = CONFIG["sijos"]
    timber_sections = settings.get("GL28h_pagal_sija_mm",
                                   dict.fromkeys(settings["eiles"], settings["GL28h_mm"]))
    rafter_sections = ROOF.get("gegniu_skerspjuviai_mm",
                               [ROOF["gegnes_GL28h_mm"]] * len(RAFTERS))
    supports = {}
    members = []
    for row, y in ROWS.items():
        axes = np.array(SNOW["siju_atramu_asis_X_mm"][row]) / 1000
        supports.update({(x, y): row for x in axes})
        xmin, xmax = np.array(settings.get("X_pagal_sija_mm", {}).get(row, settings["X_mm"])) / 1000
        stations = sorted(set([xmin, xmax, *RAFTERS, *axes]))
        section = timber(*(np.array(timber_sections[row]) / 1000)) if row in timber_sections else heb
        sections = [section] * (len(stations) - 1)
        members.append(Member(row, (None, y), stations, sections, None))

    for i, x in enumerate(RAFTERS):
        stations = [Y_MIN, *ROWS.values(), Y_MAX]
        section = timber(*(np.array(rafter_sections[i]) / 1000))
        members.append(Member(f"G{i+1:02d}", (x, None), stations,
                              [section] * (len(stations)-1), tuple(STRIP_EDGES[i:i+2])))
    return members, supports


def snow_pressure(x, case):
    foot = case["bazine_kN_m2"]
    width = case["sankaupos_plotis_m"]
    if not width:
        return foot
    return foot + (case["ties_namu_kN_m2"] - foot) * max(0, 1 - (X_MAX-x) / width)


def snow_strip(a, b, case):
    toe = X_MAX-case["sankaupos_plotis_m"]
    xs = [a, toe, b] if a < toe < b else [a, b]
    return sum((snow_pressure(u, case) + snow_pressure(v, case)) * (v-u)/2
               for u, v in zip(xs, xs[1:]))


def local_matrix(length, EI):
    l = length
    return EI / l**3 * np.array([[12, 6*l, -12, 6*l],
                                [6*l, 4*l*l, -6*l, 2*l*l],
                                [-12, -6*l, 12, -6*l],
                                [6*l, 2*l*l, -6*l, 4*l*l]])


def xy_at(member, x):
    return (x, member.xy[1]) if member.area is None else (member.xy[0], x)


def solve(case, members, supports, g_area):
    dofs = {}

    def dof(key):
        return dofs.setdefault(key, len(dofs))

    spans = []
    for member in members:
        for i, (a, b) in enumerate(zip(member.stations, member.stations[1:])):
            u, v = xy_at(member, a), xy_at(member, b)
            index = np.array([dof(u), dof((member.name, a)),
                              dof(v), dof((member.name, b))])
            length = b-a
            section = member.sections[i]
            q_g = section.mass * GRAVITY
            q_s = 0.0
            if member.area:
                left, right = member.area
                q_g += g_area * (right-left)
                q_s = snow_strip(left, right, case)
            q = np.array([q_g + q_s, q_g * SNOW["gamma_G"] + q_s * SNOW["gamma_S"]])
            k = local_matrix(length, section.E * section.I)
            load = -np.outer(np.array([length/2, length**2/12, length/2, -length**2/12]), q)
            spans.append((member, a, length, section, index, k, load, q))

    stiffness = np.zeros((len(dofs), len(dofs)))
    loads = np.zeros((len(dofs), 2))
    for _, _, _, _, index, k, load, _ in spans:
        stiffness[np.ix_(index, index)] += k
        loads[index] += load
    fixed = [dofs[xy] for xy in supports]
    free = sorted(set(range(len(dofs))) - set(fixed))
    disp = np.zeros_like(loads)
    disp[free] = np.linalg.solve(stiffness[np.ix_(free, free)], loads[free])
    reactions = stiffness @ disp - loads
    assert np.max(np.abs(reactions[free])) < 1e-6
    applied = sum(length*q for _, _, length, _, _, _, _, q in spans)
    np.testing.assert_allclose(reactions[fixed].sum(axis=0), applied, rtol=1e-8)
    np.testing.assert_allclose(
        np.array(list(supports)).T @ reactions[fixed],
        sum(np.outer(np.mean([xy_at(m, a), xy_at(m, a+l)], axis=0), l*q)
            for m, a, l, _, _, _, _, q in spans), rtol=1e-8)

    paths = {m.name: [] for m in members}
    stats = {m.name: {"poslinkis_mm": 0.0, "M_Ed_kNm": 0.0, "sigma_Ed_MPa": 0.0}
             for m in members}
    f_md = SNOW["GL28h_kmod"] * SNOW["GL28h_fmk_MPa"] / SNOW["GL28h_gammaM"]
    b3_support = None
    b3_outermost_support = max(x for (x, _), row in supports.items() if row == "B3")
    for m, a, length, section, index, k, load, q in spans:
        w = disp[index, 0]
        end_force = k @ disp[index] - load
        if m.name == "B3" and a == b3_outermost_support:
            b3_support = {"V_Ed_kN": round(abs(end_force[0, 1]), 2),
                     "M_Ed_kNm": round(abs(end_force[1, 1]), 2)}
        metric = stats[m.name]
        n = max(2, int(np.ceil(length / .08)))
        samples = np.linspace(0, length, n+1)
        for t in samples:
            r = t / length
            shape = np.array([1 - 3*r*r + 2*r**3, length*(r-2*r*r+r**3),
                              3*r*r-2*r**3, length*(-r*r+r**3)])
            dz = shape @ w - q[0] * t*t*(length-t)**2 / (24*section.E*section.I)
            paths[m.name].append((*xy_at(m, a+t), dz))
            metric["poslinkis_mm"] = max(metric["poslinkis_mm"], abs(dz)*1000)
        v, moment = end_force[:2, 1]
        peak = np.clip(v / q[1], 0, length)
        moment_at = [(-moment+v*t-q[1]*t*t/2, t) for t in (0, peak, length)]
        peak_moment, at = max(moment_at, key=lambda pair: abs(pair[0]))
        demand = abs(peak_moment)
        stress = demand / section.W / 1000
        metric["M_Ed_kNm"] = max(metric["M_Ed_kNm"], demand)
        metric["sigma_Ed_MPa"] = max(metric["sigma_Ed_MPa"], stress)
        if section.wood:
            ratio = stress / f_md
            if ratio >= metric.get("medienos_lenkimo_santykis", 0):
                metric["medienos_lenkimo_santykis"] = ratio
                metric["medienos_kritine_koordinate_m"] = a + at
                metric["medienos_sigma_Ed_MPa"] = stress

    return paths, {
        "sniegas_kN": round(snow_strip(X_MIN, X_MAX, case)*(Y_MAX-Y_MIN), 2),
        "G_sumuota_kN": round(applied[0] - snow_strip(X_MIN, X_MAX, case)*(Y_MAX-Y_MIN), 2),
        "B3_iskaisa_ties_atrama": b3_support,
        "B3_galo_poslinkis_mm": round(-paths["B3"][-1][2]*1000, 3),
        "elementai": {k: {field: round(v, 3) for field, v in d.items()} for k, d in stats.items()},
        "atramu_reakcijos": [
            {"sija": row, "X_mm": round(x*1000), "Y_mm": round(y*1000),
             "SLS_kN": round(reactions[dofs[x, y], 0], 2),
             "ULS_kN": round(reactions[dofs[x, y], 1], 2)}
            for (x, y), row in supports.items()
        ]
    }


def calculate(g_area):
    members, supports = geometry()
    result = {"paklotas_skersiniai_danga_kN_m2": round(g_area, 4), "scenarijai": {}}
    views = []
    for case in SNOW["scenarijai"]:
        paths, stats = solve(case, members, supports, g_area)
        result["scenarijai"][case["id"]] = stats
        views.append((case, paths, stats))
    return views, supports, result


def write_results(result):
    path = FOLDER / "Sniegas.json"
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)


if __name__ == "__main__":
    raise SystemExit("Vykdykite sniegas_blender.py atidarytame Blender modelyje.")
