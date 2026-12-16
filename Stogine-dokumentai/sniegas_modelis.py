"""Modelio geometrija, kurią palaiko supaprastinta vertikalaus lenkimo schema."""
import hashlib
import json

import bmesh
import bpy
import numpy as np

import sniegas as calc

SHARED = (1, 2, 13, 14, 15)
MONITORED = (*SHARED, 3, 16, 17)
SOURCE_NAME = "01 • Stoginė ir sandėliukas"
ROWS = ("B1", "B4", "B2", "B3")
TOL = 1.0  # mm


def collections():
    scene = bpy.data.scenes.get(SOURCE_NAME)
    if scene is None:
        raise ValueError(f"Nerasta pagrindinė scena „{SOURCE_NAME}“.")
    children = scene.collection.children
    cols = {int(c.name.split()[1]): c for c in children
            if c.name.startswith("K ") and c.name.split()[1].isdigit()}
    missing = set(MONITORED) - cols.keys()
    if missing:
        raise ValueError(f"Trūksta modelio kolekcijų: {sorted(missing)}.")
    require(not any(cols[index].children for index in MONITORED),
            "Skaičiavimo kolekcijose laikančius objektus laikykite tiesiogiai.")
    return cols


def points(obj):
    local = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
    obj.data.vertices.foreach_get("co", local)
    matrix = np.array(obj.matrix_world)
    return 1000 * (local.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3])


def signature(cols, input_bytes):
    digest = hashlib.sha256(input_bytes)
    for index in sorted(MONITORED):
        for obj in sorted(cols[index].all_objects, key=lambda item: item.name):
            digest.update(f"{index}:{obj.name}:{obj.type}:{obj.get('Registras')}\n".encode())
            if obj.type == "MESH":
                digest.update(np.rint(points(obj) * 100).astype("<i8").tobytes())
                for elements, field in ((obj.data.loops, "vertex_index"),
                                        (obj.data.polygons, "loop_total")):
                    indices = np.empty(len(elements), dtype=np.int32)
                    elements.foreach_get(field, indices)
                    digest.update(indices.astype("<i4", copy=False).tobytes())
                digest.update(str([(mod.type, mod.show_viewport) for mod in obj.modifiers]).encode())
    return digest.hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def meshes(group):
    return [o for o in group.objects if o.type == "MESH"]


def structural_points(obj):
    require(not obj.data.is_editmode, "Baikite geometrijos redagavimą ir įjunkite „Object Mode“.")
    require(all(mod.type in {"BEVEL", "WEIGHTED_NORMAL"} or not mod.show_viewport for mod in obj.modifiers),
            f"„{obj.name}“ turi skaičiavimo schemoje nepalaikomą modifikatorių.")
    return points(obj)


def pair(values):
    return [round(float(values.min()), 2), round(float(values.max()), 2)]


def rectangular(obj, xyz):
    # Visos aštuonios gretasienio viršūnės, narį išlyginus stogo nuolydžio plokštumoje.
    bounds = np.array([xyz.min(axis=0), xyz.max(axis=0)])
    corner_bits = xyz > bounds.mean(axis=0)
    sides = np.where(corner_bits, bounds[1], bounds[0])
    require(len(np.unique(corner_bits, axis=0)) == 8 and np.max(np.abs(xyz - sides)) <= TOL,
            f"„{obj.name}“ geometrija nebeatitinka stačiakampio skerspjūvio.")


def steel_profile(xyz):
    yz = xyz[:, 1:] - xyz[:, 1:].min(axis=0)
    # Skerspjūvis nepriklauso nuo sijos vietos ar jos bendro ilgio.
    section = np.unique(np.rint(yz * 10).astype(int), axis=0).tolist()
    return hashlib.sha256(json.dumps(section).encode()).hexdigest()


def projected_volume(obj):
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        return bm.calc_volume() * abs(obj.matrix_world.to_3x3().determinant())
    finally:
        bm.free()


def read(cols, config):
    roof = config["stogas"]
    beams = config["sijos"]
    snow = config["sniego_patikra"]
    slope = roof["nuolydis"]
    membranes = meshes(cols[17])
    require(len(membranes) == 1, "K 17 kolekcijoje reikia vientiso stogo kontūro objekto.")
    roof_xyz = structural_points(membranes[0])
    roof_xyz[:, 2] += slope * roof_xyz[:, 1]
    rectangular(membranes[0], roof_xyz)
    roof["X_mm"], roof["Y_mm"] = pair(roof_xyz[:, 0]), pair(roof_xyz[:, 1])

    rafts, support_y, beam_x, wood, steel = [], {}, {}, {}, {}
    rafters = [o for o in meshes(cols[15]) if o.get("Registras") == "M04 • gegnės"]
    require(len(rafters) >= 2, "K 15 kolekcijoje reikia bent dviejų gegnių su M04 žyma.")
    for obj in rafters:
        xyz = structural_points(obj)
        xyz[:, 2] += slope * xyz[:, 1]
        rectangular(obj, xyz)
        x, y, z = (pair(xyz[:, i]) for i in range(3))
        require(max(abs(a-b) for a,b in zip(y, roof["Y_mm"])) <= TOL,
                f"„{obj.name}“ išilginės ribos skiriasi nuo stogo ribų.")
        rafts.append((round(sum(x)/2, 2), [round(x[1]-x[0], 2), round(z[1]-z[0], 2)], z[0]))
    rafts.sort()
    axes = [r[0] for r in rafts]
    require(len(set(axes)) == len(axes) and roof["X_mm"][0] <= axes[0] < axes[-1] <= roof["X_mm"][1],
            "Gegnių ašys dubliuojasi arba patenka už stogo kontūro.")
    z0 = round(float(np.median([r[2] for r in rafts])), 2)
    require(max(abs(z-z0) for _,_,z in rafts) <= TOL, "Gegnių apačios nesudaro bendros atrėmimo plokštumos.")
    roof["gegnes_apacia_Y0_mm"] = z0
    roof["gegniu_asys_X_mm"] = axes
    roof["gegniu_skerspjuviai_mm"] = [r[1] for r in rafts]

    beam_objects = [*meshes(cols[1]), *meshes(cols[14])]
    require(sorted(o.name.split(" • ")[0] for o in beam_objects) == sorted(ROWS),
            "K 01 ir K 14 kolekcijose turi būti po vieną siją B1, B4, B2 ir B3.")
    for obj in beam_objects:
        row = obj.name.split(" • ")[0]
        xyz = structural_points(obj)
        xyz[:, 2] += slope * xyz[:, 1]
        x, y, z = (pair(xyz[:, i]) for i in range(3))
        require(x[0] <= axes[0] < axes[-1] <= x[1] and abs(z[-1]-z0) <= TOL,
                f"„{obj.name}“ nesiekia visų gegnių arba jų atrėmimo plokštumos.")
        beam_x[row] = x
        support_y[row] = round(sum(y)/2, 2)
        if row in beams["eiles"]:
            rectangular(obj, xyz)
            require(obj.active_material and obj.active_material.name.startswith("GL28h"),
                    f"Medžiaga skaičiavimui turi būti GL28h: „{obj.name}“.")
            wood[row] = [round(y[1]-y[0], 2), round(z[1]-z[0], 2)]
        else:
            steel[row] = steel_profile(xyz)

    require(steel == snow.get("HE260B_modelio_skerspjuvio_parasai"),
            "Pakito B1 arba B4 plieninis profilis. Reikia atnaujinti jo skaičiavimo duomenis.")
    require(all(support_y[a] < support_y[b] for a,b in zip(ROWS, ROWS[1:])),
            "Sijų eilių seka neatitinka skaičiavimo schemos.")
    roof["atramu_asys_Y_mm"] = [support_y[row] for row in ROWS]
    beams["GL28h_pagal_sija_mm"] = wood
    beams["X_pagal_sija_mm"] = beam_x

    support_x = {row: [] for row in ROWS}
    for obj in [*meshes(cols[2]), *meshes(cols[13])]:
        xyz = structural_points(obj)
        x, y = [round(sum(pair(xyz[:, i]))/2, 2) for i in (0,1)]
        row = min(ROWS, key=lambda r: abs(support_y[r]-y))
        require(abs(support_y[row]-y) <= TOL and beam_x[row][0] <= x <= beam_x[row][1],
                f"„{obj.name}“ ašis nepatenka po sija.")
        support_x[row].append(x)
    for row, axes_x in support_x.items():
        require(len(set(axes_x)) == len(axes_x) and len(axes_x) >= 2,
                f"{row} reikia bent dviejų skirtingų atramų ašių.")
    snow["siju_atramu_asis_X_mm"] = {row: sorted(xs) for row,xs in support_x.items()}

    density = config["skaiciavimui"]["tankio_prielaidos_kg_m3"]
    deck = meshes(cols[16])
    require(deck and all(projected_volume(o) > 0 for o in deck),
            "K 16 kolekcijoje reikia tūrinių OSB pakloto objektų.")
    deck_mass = sum(projected_volume(o) for o in deck) * density["OSB"]
    blocking = [o for o in meshes(cols[15]) if o not in rafters]
    deck_mass += sum(projected_volume(o) for o in blocking) * density["GL28h"]
    area = np.prod([r[1]-r[0] for r in (roof["X_mm"], roof["Y_mm"])]) / 1e6
    g_area = deck_mass * calc.GRAVITY / area + snow["dangos_ir_priedu_prielaida_kN_m2"]
    return config, g_area
