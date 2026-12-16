"""Iš skaičiavimo rezultatų sukuria dvi Blender peržiūros scenas."""
from pathlib import Path
import math
import json
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sniegas as calc
import sniegas_modelis as model

INK = (.87, .92, .99, 1)
MUTED = (.31, .39, .51, 1)
REFERENCE = (.32, .40, .53, 1)
DEFORMED = (.08, .68, .83, 1)
BASE = (.25, .48, .98, 1)
DRIFT = (1, .32, .14, 1)
FAIL = (1, .08, .09, 1)
AMBER = (1, .58, .08, 1)
COMMAND_TEXT = "Sniego scenų valdymas.py"
RECHECK = "Patikrinkite būseną · paleiskite sniego scenų valdymą"
STALE = "Rezultatai pasenę · perskaičiuokite sniego scenas"
GENERATED = "Sniego scenų sugeneruota kolekcija"
BASELINE = "Sniego modelio parašas"
FRAME_VIEW = "Karkasas ir apkrovos"
ANALYSIS_VIEW = "Skaičiuotos ašys ir įlinkiai"
LEGACY_GROUPS = ("Atskaita • neapkrautos ašys", "Apkrautos ašys • G + S",
                 "Sniego slėgis • kN/m²", "Legenda ir kamera")


def collection(scene, name):
    out = bpy.data.collections.new(name)
    scene.collection.children.link(out)
    out[GENERATED] = True
    return out


def attach(group, obj, color):
    group.objects.link(obj)
    obj.color = color
    apply_viewport_material(obj)
    return obj


def apply_viewport_material(obj):
    if obj.type not in {"CURVE", "FONT", "MESH"} or obj.data.materials:
        return
    color = tuple(obj.color)
    name = "Sniego schema • " + " ".join(f"{channel:.6f}" for channel in color[:3])
    material = bpy.data.materials.get(name)
    if material is None:
        material = bpy.data.materials.new(name)
        material.diffuse_color = color
        material.use_nodes = True
        shader = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value = color
    obj.data.materials.append(material)


def wire(group, name, points, radius, color):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = 2
    spline = data.splines.new("POLY")
    spline.points.add(len(points)-1)
    for vertex, point in zip(spline.points, points):
        vertex.co = (*point, 1)
    return attach(group, bpy.data.objects.new(name, data), color)


def text(group, name, message, location, size, rotation, color=INK):
    data = bpy.data.curves.new(name, "FONT")
    data.body = message
    data.size = size
    obj = attach(group, bpy.data.objects.new(name, data), color)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def arrow(group, x, y, z, pressure):
    sides = 10
    top = z + .22 + pressure * .22
    vertices = [(x, y, z)]
    for h, radius in ((z+.18, .092), (z+.18, .027), (top, .027)):
        for i in range(sides):
            angle = i * 2 * math.pi / sides
            vertices.append((x+radius*math.cos(angle), y+radius*math.sin(angle), h))
    faces = []
    for i in range(sides):
        j = (i+1) % sides
        faces.extend([(0, j+1, i+1), (i+1, j+1, j+11, i+11),
                      (i+11, j+11, j+21, i+21)])
    faces.append(tuple(range(21, 31)))
    name = f"Sniego slėgis • {pressure:.2f} kN/m²"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    fraction = (pressure-1.28) / (5-1.28)
    obj = attach(group, bpy.data.objects.new(name, mesh),
                 tuple(a + (b-a)*fraction for a, b in zip(BASE, DRIFT)))
    obj["Sniegas kN/m²"] = round(pressure, 3)


def roof_z(y):
    return calc.ROOF["gegnes_apacia_Y0_mm"] / 1000 - calc.ROOF["nuolydis"] * y


def configure_shading(shading):
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.background_type = "WORLD"
    shading.show_shadows = False
    shading.show_cavity = False
    shading.show_object_outline = False


def analysis_layer(scene, name, excluded):
    layer = scene.view_layers.get(name) or scene.view_layers.new(name)
    for group in layer.layer_collection.children:
        group.exclude = group.collection in excluded
    return layer


def clear_generated(scene):
    for group in list(scene.collection.children):
        legacy = not scene.get(BASELINE) and group.name.rsplit(".", 1)[0] in LEGACY_GROUPS
        if not (group.get(GENERATED) or legacy):
            continue
        for obj in list(group.objects):
            # A user may have linked a diagram object somewhere else.
            group.objects.unlink(obj)
            if not obj.users_collection:
                data = obj.data
                bpy.data.objects.remove(obj)
                if data and not data.users:
                    bpy.data.batch_remove(ids=(data,))
        bpy.data.collections.remove(group)


def create_scene(number, case, paths, stats, supports, cols, baseline):
    name = f"{number} • {case['pavadinimas']}"
    scene = next((s for s in bpy.data.scenes if s.get("Sniego scenarijus") == case["id"]), None)
    if scene is None:
        scene = bpy.data.scenes.new(name)
    clear_generated(scene)
    scene.name = name
    scene.unit_settings.system = "METRIC"
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.get("Sniego patikros fonas") or bpy.data.worlds.new("Sniego patikros fonas")
    scene.world.color = (.025, .038, .064)
    configure_shading(scene.display.shading)

    orig = collection(scene, "Atskaita • neapkrautos ašys")
    deformed = collection(scene, "Apkrautos ašys • G + S")
    load = collection(scene, "Sniego slėgis • kN/m²")
    legend = collection(scene, "Legenda ir kamera")
    frame_groups = [cols[index] for index in model.SHARED]
    for group in frame_groups:
        if group not in scene.collection.children.values():
            scene.collection.children.link(group)
    if len(scene.view_layers) == 1:
        scene.view_layers[0].name = FRAME_VIEW
    analysis_layer(scene, FRAME_VIEW, {orig, deformed})
    analysis_layer(scene, ANALYSIS_VIEW, set(frame_groups))
    scale = calc.SNOW["poslinkio_didinimas_rodinyje"]
    for (x,y) in supports:
        wire(orig, f"Atrama • X={x:.2f} Y={y:.2f}", [(x,y,.04), (x,y,roof_z(y))], .047, REFERENCE)
    for member, samples in paths.items():
        wire(orig, member, [(x,y,roof_z(y)) for x,y,_ in samples], .018, REFERENCE)
        curve = wire(deformed, f"{member} • deformuota ašis",
                     [(x,y,roof_z(y)+scale*dz) for x,y,dz in samples],
                     .027 if member.startswith("B") else .014, DEFORMED)
        for key, value in stats["elementai"][member].items():
            curve[key] = value
        data = stats["elementai"][member]
        if data.get("medienos_lenkimo_santykis", 0) > 1:
            target = data["medienos_kritine_koordinate_m"]
            horizontal = member.startswith("B")
            x, y, dz = min(samples, key=lambda row: abs(row[0 if horizontal else 1]-target))
            z = roof_z(y)+scale*dz
            ring = [(x+.23*math.cos(a), y+.23*math.sin(a), z+.024)
                    for a in calc.np.linspace(0, 2*math.pi, 33)]
            wire(deformed, f"{member} • lenkimo orientyro viršijimas", ring, .029, FAIL)

    rafter_height = max(section[1] for section in calc.ROOF["gegniu_skerspjuviai_mm"]) / 1000
    for x in calc.np.linspace(calc.X_MIN+.53, calc.X_MAX-.05, 8):
        for y in calc.np.linspace(calc.Y_MIN+.7, calc.Y_MAX-.45, 5):
            arrow(load, x, y, roof_z(y)+rafter_height+.12, calc.snow_pressure(x, case))
    wire(orig, "Namo pusė", [(calc.X_MAX, calc.Y_MIN, .04), (calc.X_MAX, calc.Y_MAX, .04)], .028, MUTED)

    camera = attach(legend, bpy.data.objects.new("Apkrovos apžvalga", bpy.data.cameras.new("Apkrovos apžvalga")), INK)
    aim = Vector(((calc.X_MIN+calc.X_MAX)/2, (calc.Y_MIN+calc.Y_MAX)/2, 1.5))
    camera.location = aim + Vector((10.45, -16, 11.5))
    camera.rotation_euler = (aim-camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(16.4, 1.8 * (calc.X_MAX-calc.X_MIN), 2 * (calc.Y_MAX-calc.Y_MIN))
    scene.camera = camera

    def label(name, message, sx, sy, size, color=INK):
        zoom = camera.data.ortho_scale / 16.4
        location = camera.location + camera.rotation_euler.to_matrix() @ Vector((sx*zoom,sy*zoom,-5))
        return text(legend, name, message, location, size*zoom, camera.rotation_euler, color)

    def dec(n, digits=1):
        return f"{n:.{digits}f}".replace(".", ",")

    min_p = case["bazine_kN_m2"]
    max_p = case["ties_namu_kN_m2"]
    pressure = dec(min_p, 2) if min_p == max_p else f"{dec(min_p, 2)}–{dec(max_p, 2)}"
    worst = max(stats["elementai"].values(), key=lambda item: item["poslinkis_mm"])
    label("Antraštė", case["pavadinimas"], -7.52, 5.1, .55)
    label("Apkrova", f"{pressure} kN/m²  •  {dec(stats['sniegas_kN'])} kN sniego ant stogo",
          -7.5, 4.53, .28, INK)
    label("Legenda", f"Skaičiuotų ašių sluoksnyje · žydra G + S poslinkis ×{scale}", -7.5, -4.7, .25)
    label("Poslinkis", f"Didžiausias momentinis poslinkis {dec(worst['poslinkis_mm'])} mm",
          -7.5, -5.2, .28, DEFORMED)
    ratio = stats["elementai"]["B2"]["medienos_lenkimo_santykis"]
    label("B2", f"B2 · {ratio:.0%} lenkimo orientyro", -7.5, -5.68, .30,
          FAIL if ratio > 1 else INK)
    marker = label("Sniego rezultatų būsena", RECHECK, -7.5, 4.04, .36, AMBER)
    marker["sniego_busena"] = True
    label("Patikros apimtis", "PRELIMINARI PATIKRA", 4.7, -5.68, .24, INK)
    # Atskira erdvinė žyma padeda orientuotis sukant apžvalgą.
    text(orig, "Namo pusės žyma", "NAMO PUSĖ", (calc.X_MAX+.36, calc.Y_MIN+2.35, .05),
         .32, (0, 0, math.pi/2), INK)
    scene["Metodika"] = "Stogine-dokumentai/README.md"
    scene["Sniego scenarijus"] = case["id"]
    scene["Didinimas"] = scale
    scene[BASELINE] = baseline
    return scene


def show_status(message, baseline=None):
    for scene in bpy.data.scenes:
        if not scene.get(BASELINE):
            continue
        for obj in scene.objects:
            if obj.get("sniego_busena"):
                value = "" if scene[BASELINE] == baseline else message
                if obj.data.body != value:
                    obj.data.body = value


def check_status():
    if not any(scene.get(BASELINE) for scene in bpy.data.scenes):
        return None
    try:
        if Path(bpy.path.abspath("//Stogine-dokumentai")).resolve() != calc.FOLDER:
            show_status(RECHECK)
            return 1.0
        cols = model.collections()
        busy = any(obj.data.is_editmode for index in model.MONITORED
                   for obj in model.meshes(cols[index]))
        if busy:
            show_status("Redaguojamas karkasas · rezultatų būsena nepatikrinta")
        else:
            show_status(STALE, model.signature(cols, calc.INPUTS.read_bytes()))
    except (OSError, ValueError, ReferenceError):
        show_status(RECHECK)
    return 1.0


def before_save(_):
    # Atidarius failą be Python, rodoma saugi būsena iki pirmos patikros.
    show_status(RECHECK)


def after_save(_):
    if bpy.app.timers.is_registered(check_status):
        check_status()


class SNIEGAS_OT_perskaiciuoti(bpy.types.Operator):
    bl_idname = "sniegas.perskaiciuoti"
    bl_label = "Perskaičiuoti sniego scenas"
    bl_description = "Atnaujinti sniego apkrovą ir poslinkius pagal projekto geometriją"

    @classmethod
    def poll(cls, context):
        return model.SOURCE_NAME in bpy.data.scenes and context.mode == "OBJECT"

    def execute(self, context):
        try:
            main()
        except (ValueError, OSError, ArithmeticError, calc.np.linalg.LinAlgError) as error:
            check_status()
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        self.report({"INFO"}, "Sniego scenos 04 ir 05 perskaičiuotos.")
        return {"FINISHED"}


def draw_snow_command(menu, context):
    if model.SOURCE_NAME in bpy.data.scenes:
        menu.layout.separator()
        menu.layout.operator(SNIEGAS_OT_perskaiciuoti.bl_idname)


def start():
    if not hasattr(bpy.types, SNIEGAS_OT_perskaiciuoti.__name__):
        bpy.utils.register_class(SNIEGAS_OT_perskaiciuoti)
        bpy.types.VIEW3D_MT_object.append(draw_snow_command)
    if before_save not in bpy.app.handlers.save_pre:
        bpy.app.handlers.save_pre.append(before_save)
    if after_save not in bpy.app.handlers.save_post:
        bpy.app.handlers.save_post.append(after_save)
    if not bpy.app.timers.is_registered(check_status):
        bpy.app.timers.register(check_status, first_interval=.3)


def install_text():
    code = """# Šio projekto sniego komandai įjungti paspauskite Run Script.
# Tada 3D lange paspauskite F3 ir įveskite „Perskaičiuoti sniego scenas“.
import bpy
import sys
from pathlib import Path

folder = Path(bpy.path.abspath("//Stogine-dokumentai"))
if not (folder / "sniegas_blender.py").is_file():
    raise RuntimeError("Šalia Blender failo turi būti katalogas Stogine-dokumentai.")
if str(folder) not in sys.path:
    sys.path.insert(0, str(folder))

previous = sys.dont_write_bytecode
sys.dont_write_bytecode = True
try:
    import sniegas_blender
finally:
    sys.dont_write_bytecode = previous
sniegas_blender.start()
"""
    snippet = bpy.data.texts.get(COMMAND_TEXT) or bpy.data.texts.new(COMMAND_TEXT)
    if snippet.as_string() != code:
        snippet.clear()
        snippet.write(code)
    snippet.use_module = True
    screen = bpy.data.screens.get("Scripting")
    if screen:
        for area in screen.areas:
            if area.type == "TEXT_EDITOR":
                area.spaces.active.text = snippet


def main(*, export=True):
    if Path(bpy.path.abspath("//Stogine-dokumentai")).resolve() != calc.FOLDER:
        raise ValueError("Skaičiavimo failai turi būti greta atidaryto Blender projekto.")
    cols = model.collections()
    input_bytes = calc.INPUTS.read_bytes()
    bpy.context.view_layer.update()
    effective, g_area = model.read(cols, json.loads(input_bytes))
    baseline = model.signature(cols, input_bytes)
    calc.configure(effective)
    views, supports, result = calc.calculate(g_area)
    for number, (case, paths, stats) in enumerate(views, 4):
        create_scene(f"{number:02d}", case, paths, stats, supports, cols, baseline)
    if export:
        result["modelio_ivestys"] = {"stogas": effective["stogas"], "sijos": effective["sijos"],
                                     "siju_atramu_asis_X_mm": effective["sniego_patikra"]["siju_atramu_asis_X_mm"],
                                     "modelio_parasas": baseline}
        calc.write_results(result)
    install_text()
    start()
    show_status(STALE, baseline)


if __name__ == "__main__":
    main()
