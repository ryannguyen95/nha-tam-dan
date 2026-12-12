"""Build a house in Blender from house.json and render it.

Run headless:
  blender -b -P build_house.py -- --spec output/version1/house.json --out output/version1/04-massing --mode clay --cutaway

Coordinates (meters): x = across the lot (left -> right seen from the street),
y = into the lot (y=0 is the street facade), z = up. Walls are centerlines.
See reference/house-spec.md for the full schema.
"""
import argparse
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------- args

def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True, help="output directory for renders")
    p.add_argument("--mode", choices=["clay", "final"], default="clay")
    p.add_argument("--cameras", default="all",
                   help="'all', 'none' or comma separated camera ids (auto: _front,_aerial)")
    p.add_argument("--keyframes", action="store_true",
                   help="render <id>__start.png and <id>__end.png for cameras with an 'end'")
    p.add_argument("--cutaway", action="store_true", help="aerial cutaway render per floor")
    p.add_argument("--samples", type=int)
    p.add_argument("--res", help="WIDTHxHEIGHT, overrides spec.render.resolution")
    p.add_argument("--percent", type=int, default=100, help="resolution percentage (drafts: 50)")
    p.add_argument("--save-blend", help="path of the .blend file to save")
    p.add_argument("--no-render", action="store_true")
    return p.parse_args(argv)


# ---------------------------------------------------------------- materials

MATERIAL_LIBRARY = {
    "clay": {"color": "#dcd9d3", "roughness": 0.9},
    "paint_white": {"color": "#efece6", "roughness": 0.85},
    "paint_warm": {"color": "#e3d7c3", "roughness": 0.85},
    "paint_grey": {"color": "#8f8e8a", "roughness": 0.85},
    "concrete": {"color": "#9c9a95", "roughness": 0.9},
    "exposed_concrete": {"color": "#b3b0aa", "roughness": 0.8},
    "plaster_neighbor": {"color": "#cfc8bb", "roughness": 0.95},
    "wood": {"color": "#7b4f2e", "roughness": 0.5},
    "wood_light": {"color": "#c09a6b", "roughness": 0.5},
    "wood_floor": {"color": "#9c6b43", "roughness": 0.35},
    "tile_light": {"color": "#d9d5cd", "roughness": 0.2},
    "tile_dark": {"color": "#4b4947", "roughness": 0.3},
    "terrazzo": {"color": "#cfcac0", "roughness": 0.25},
    "stone": {"color": "#b6afa3", "roughness": 0.7},
    "brick": {"color": "#9c4f2e", "roughness": 0.85},
    "metal_dark": {"color": "#262626", "roughness": 0.35, "metallic": 1.0},
    "metal_light": {"color": "#bdbdbd", "roughness": 0.3, "metallic": 1.0},
    "fabric": {"color": "#7b7d78", "roughness": 0.95},
    "fabric_light": {"color": "#d6d0c4", "roughness": 0.95},
    "plant": {"color": "#3e6a2b", "roughness": 0.8},
    "grass": {"color": "#4e6a33", "roughness": 1.0},
    "asphalt": {"color": "#3b3b3b", "roughness": 0.95},
    "roof_tile": {"color": "#8a3b2a", "roughness": 0.7},
    "glass": {"glass": True},
}

MATERIAL_LIBRARY["clay_context"] = {"color": "#8d8a85", "roughness": 0.95}
# Context (neighbors, street, ground) stays darker in clay renders so the house reads.
CLAY_CONTEXT = {"plaster_neighbor", "grass", "asphalt"}


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


def set_input(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return


class Materials:
    def __init__(self, overrides, clay):
        self.defs = dict(MATERIAL_LIBRARY)
        self.defs.update(overrides or {})
        self.clay = clay
        self.cache = {}

    def get(self, name):
        name = name or "paint_white"
        d = self.defs.get(name)
        if d is None:
            print(f"[warn] unknown material '{name}', using paint_white")
            name, d = "paint_white", self.defs["paint_white"]
        if d.get("glass"):
            key = "glass"
        elif self.clay and name in CLAY_CONTEXT:
            key, d = "clay_context", self.defs["clay_context"]
        elif self.clay:
            key, d = "clay", self.defs["clay"]
        else:
            key = name
        if key in self.cache:
            return self.cache[key]
        mat = self._glass() if d.get("glass") else self._principled(key, d)
        self.cache[key] = mat
        return mat

    def _principled(self, key, d):
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        set_input(bsdf, ["Base Color"], hex_to_rgba(d.get("color", "#cccccc")))
        set_input(bsdf, ["Roughness"], d.get("roughness", 0.6))
        set_input(bsdf, ["Metallic"], d.get("metallic", 0.0))
        if d.get("emission"):
            set_input(bsdf, ["Emission Color", "Emission"], hex_to_rgba(d["emission"]))
            set_input(bsdf, ["Emission Strength"], d.get("emission_strength", 5.0))
        mat.diffuse_color = hex_to_rgba(d.get("color", "#cccccc"))
        return mat

    def _glass(self):
        # Glass that does not block sunlight: shadow rays see a transparent shader.
        mat = bpy.data.materials.new("glass")
        mat.use_nodes = True
        nt = mat.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        glass = nt.nodes.new("ShaderNodeBsdfGlass")
        glass.inputs["Color"].default_value = (0.92, 0.96, 0.97, 1.0)
        glass.inputs["Roughness"].default_value = 0.0
        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        lp = nt.nodes.new("ShaderNodeLightPath")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
        nt.links.new(glass.outputs[0], mix.inputs[1])
        nt.links.new(transp.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        mat.diffuse_color = (0.6, 0.75, 0.8, 0.3)
        return mat


# ---------------------------------------------------------------- geometry helpers

BOX_FACES = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]


def box_verts(x0, y0, z0, x1, y1, z1):
    return [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]


def mesh_object(name, verts, faces, mat, coll):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    # Outward normals are required: the boolean solver decides inside/outside from them.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def box(name, mn, mx, mat, coll):
    return mesh_object(name, box_verts(*mn, *mx), BOX_FACES, mat, coll)


def rect_box(name, rect, z0, z1, mat, coll):
    x, y, w, d = rect
    return box(name, (x, y, z0), (x + w, y + d, z1), mat, coll)


def oriented_box(name, a, b, local_min, local_max, mat, coll):
    """Box in the local frame of segment a->b (x along the segment, y across, z up)."""
    obj = box(name, local_min, local_max, mat, coll)
    obj.location = (a[0], a[1], 0.0)
    obj.rotation_euler = (0.0, 0.0, math.atan2(b[1] - a[1], b[0] - a[0]))
    return obj


def add_boolean(target, cutter):
    mod = target.modifiers.new(f"cut_{cutter.name}", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    try:
        mod.solver = "EXACT"
    except Exception:
        pass
    cutter.display_type = "WIRE"


def bake_booleans(cutter_coll):
    """Apply every boolean and delete the cutters.

    A cutter hidden from render is not evaluated by the render depsgraph, so an
    unapplied boolean silently does nothing in the final image (sealed rooms,
    black interiors). Baking makes the cut geometry real.
    """
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for obj in list(bpy.data.objects):
        if obj.type != "MESH" or not any(m.type == "BOOLEAN" for m in obj.modifiers):
            continue
        baked = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
        old = obj.data
        obj.modifiers.clear()
        obj.data = baked
        bpy.data.meshes.remove(old)
    for cutter in list(cutter_coll.objects):
        bpy.data.objects.remove(cutter, do_unlink=True)
    bpy.data.collections.remove(cutter_coll)


def new_collection(name, parent=None):
    coll = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(coll)
    return coll


# ---------------------------------------------------------------- builder

class HouseBuilder:
    def __init__(self, spec, mats, spec_dir):
        self.spec = spec
        self.mats = mats
        self.spec_dir = spec_dir
        self.defaults = {"wall_thickness": 0.2, "interior_wall_thickness": 0.1,
                         "floor_height": 3.4, "slab": 0.15, **spec.get("defaults", {})}
        self.lot = spec["lot"]
        self.floor_colls = {}
        self.cutters = new_collection("CUTTERS")
        self.site = new_collection("SITE")
        self.roof_coll = new_collection("ROOF")
        self.lights = new_collection("LIGHTS")
        self.floors = spec["floors"]
        self.top_z = 0.0

    # -- per floor -------------------------------------------------------
    def floor_height(self, fl):
        return fl.get("height", self.defaults["floor_height"])

    def footprint(self, fl):
        if "footprint" in fl:
            return fl["footprint"]
        xs, ys = [], []
        for w in fl.get("walls", []):
            t = self.wall_t(w) / 2
            for p in (w["a"], w["b"]):
                xs += [p[0] - t, p[0] + t]
                ys += [p[1] - t, p[1] + t]
        if not xs:
            return [0, 0, self.lot["width"], self.lot["depth"]]
        return [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)]

    def wall_t(self, w):
        if "t" in w:
            return w["t"]
        if w.get("kind") == "interior":
            return self.defaults["interior_wall_thickness"]
        return self.defaults["wall_thickness"]

    def build(self):
        elevation = 0.0
        for i, fl in enumerate(self.floors):
            e = fl.get("elevation", elevation)
            fl["_e"] = e
            coll = new_collection(fl["id"])
            self.floor_colls[fl["id"]] = coll
            self.build_slab(fl, e, coll, ground=(i == 0))
            self.build_rooms(fl, e, coll)
            self.build_walls(fl, e, coll)
            self.build_stairs(fl, e, coll)
            self.build_props(fl, e, coll)
            elevation = e + self.floor_height(fl)
        self.top_z = elevation
        self.build_roof(elevation)
        self.build_site()
        bake_booleans(self.cutters)

    def build_slab(self, fl, e, coll, ground):
        s = self.defaults["slab"]
        fp = self.footprint(fl)
        # Ground floor slab runs down to the ground, so a raised floor reads as a plinth.
        z0 = min(-0.15, e - 0.15) if ground else e - s
        slab = rect_box(f"{fl['id']}_slab", fp, z0, e, self.mats.get(fl.get("slab_material", "concrete" if ground else "paint_white")), coll)
        for j, v in enumerate(fl.get("voids", [])):
            rect = v["rect"] if isinstance(v, dict) else v
            cutter = rect_box(f"{fl['id']}_void{j}", rect, z0 - 0.05, e + 0.05, None, self.cutters)
            add_boolean(slab, cutter)

    def build_rooms(self, fl, e, coll):
        for r in fl.get("rooms", []):
            if r.get("kind") == "void":
                continue
            mat = self.mats.get(r.get("floor_material", "tile_light"))
            # A room "within" another (en-suite WC in a bedroom) sits 3 mm higher: no z-fighting.
            lift = 0.003 if r.get("within") else 0.0
            rect_box(f"{fl['id']}_{r['id']}_floor", r["rect"], e + lift, e + 0.01 + lift, mat, coll)
            if self.mats.clay is False and r.get("light", not r.get("outdoor", False)):
                self.room_light(fl, r, e)

    def room_light(self, fl, r, e):
        x, y, w, d = r["rect"]
        h = r.get("ceiling", self.floor_height(fl) - self.defaults["slab"])
        data = bpy.data.lights.new(f"{fl['id']}_{r['id']}_light", "AREA")
        data.shape = "RECTANGLE"
        data.size, data.size_y = max(0.3, w * 0.5), max(0.3, d * 0.5)
        data.energy = r.get("light_watts", 12.0 * w * d)
        data.color = (1.0, 0.9, 0.78)
        obj = bpy.data.objects.new(data.name, data)
        obj.location = (x + w / 2, y + d / 2, e + h - 0.02)
        self.lights.objects.link(obj)

    def build_walls(self, fl, e, coll):
        h_floor = self.floor_height(fl)
        openings_by_wall = {}
        for o in fl.get("openings", []):
            openings_by_wall.setdefault(o["wall"], []).append(o)
        for w in fl.get("walls", []):
            a, b = w["a"], w["b"]
            t = self.wall_t(w)
            length = math.dist(a, b)
            h = w.get("h", h_floor)
            ext = t / 2 if w.get("extend", True) else 0.0
            mat = self.mats.get(w.get("material", "paint_white"))
            wall = oriented_box(f"{fl['id']}_{w['id']}", a, b,
                                (-ext, -t / 2, 0.0), (length + ext, t / 2, h), mat, coll)
            wall.location.z = e
            for k, o in enumerate(openings_by_wall.get(w["id"], [])):
                self.build_opening(fl, w, wall, o, k, a, b, t, e, coll)

    def build_opening(self, fl, w, wall, o, k, a, b, t, e, coll):
        at, width = o["at"], o["width"]
        sill = o.get("sill", 0.0 if o["kind"] in ("door", "sliding_door", "glass_door", "opening", "garage") else 0.9)
        height = o.get("height", 2.2 if o["kind"] != "window" else 1.4)
        tag = f"{fl['id']}_{w['id']}_o{k}"
        # Never let a cutter face be coplanar with a wall face: the EXACT solver then
        # leaves a degenerate n-gon across the hole. Overshoot by 5 cm where they touch.
        top = sill + height
        cz0 = sill - 0.05 if sill <= 0.001 else sill
        cz1 = top + 0.05 if top >= w.get("h", self.floor_height(fl)) - 0.001 else top
        cutter = oriented_box(f"{tag}_cut", a, b, (at, -t, cz0), (at + width, t, cz1), None, self.cutters)
        cutter.location.z = e
        add_boolean(wall, cutter)
        kind = o["kind"]
        frame_mat = self.mats.get(o.get("frame_material", "metal_dark"))
        fw = 0.05

        def part(name, lmin, lmax, mat):
            ob = oriented_box(f"{tag}_{name}", a, b, lmin, lmax, mat, coll)
            ob.location.z = e
            return ob

        if kind in ("window", "glass_door"):
            part("glass", (at, -0.01, sill), (at + width, 0.01, sill + height), self.mats.get("glass"))
            part("fr_l", (at, -0.03, sill), (at + fw, 0.03, sill + height), frame_mat)
            part("fr_r", (at + width - fw, -0.03, sill), (at + width, 0.03, sill + height), frame_mat)
            part("fr_t", (at, -0.03, sill + height - fw), (at + width, 0.03, sill + height), frame_mat)
            part("fr_b", (at, -0.03, sill), (at + width, 0.03, sill + fw), frame_mat)
            mullions = o.get("mullions", 1 if width > 1.6 else 0)
            for m in range(mullions):
                cx = at + width * (m + 1) / (mullions + 1)
                part(f"mul{m}", (cx - fw / 2, -0.03, sill), (cx + fw / 2, 0.03, sill + height), frame_mat)
            for m in range(o.get("transoms", 0)):  # horizontal bars, e.g. black grid windows
                cz = sill + height * (m + 1) / (o["transoms"] + 1)
                part(f"tr{m}", (at, -0.03, cz - fw / 2), (at + width, 0.03, cz + fw / 2), frame_mat)
        elif kind == "door" and o.get("panel", True):
            part("leaf", (at + 0.02, -0.02, sill), (at + width - 0.02, 0.02, sill + height - 0.02),
                 self.mats.get(o.get("material", "wood")))
        elif kind == "sliding_door" and o.get("panel", True):
            # Leaf parked open beside the opening, just off the wall face on the `flip` side.
            side = -1 if o.get("flip") else 1
            p0, p1 = (at - width, at) if o.get("slide", "left") == "left" else (at + width, at + 2 * width)
            y0 = side * (t / 2 + 0.01)
            part("leaf", (p0, min(y0, y0 + side * 0.04), sill), (p1, max(y0, y0 + side * 0.04), sill + height - 0.02),
                 self.mats.get(o.get("material", "wood")))
        elif kind == "garage" and o.get("panel", False):
            part("leaf", (at, -0.03, sill + height * 0.75), (at + width, 0.03, sill + height),
                 self.mats.get(o.get("material", "metal_dark")))

    def build_stairs(self, fl, e, coll):
        for j, s in enumerate(fl.get("stairs", [])):
            x, y, w, d = s["rect"]
            rise = s.get("rise", self.floor_height(fl))
            z_base = e + s.get("from_z", 0.0)
            n = s.get("steps", max(2, round(rise / 0.17)))
            direction = s.get("dir", "+y")
            mat = self.mats.get(s.get("material", "wood"))
            run_len = d if direction in ("+y", "-y") else w
            tread, riser = run_len / n, rise / n
            for i in range(n):
                z1 = z_base + riser * (i + 1)
                z0 = max(z_base, z1 - riser - 0.18)  # floating 18cm treads
                if direction == "+y":
                    mn, mx = (x, y + i * tread, z0), (x + w, y + (i + 1) * tread, z1)
                elif direction == "-y":
                    mn, mx = (x, y + d - (i + 1) * tread, z0), (x + w, y + d - i * tread, z1)
                elif direction == "+x":
                    mn, mx = (x + i * tread, y, z0), (x + (i + 1) * tread, y + d, z1)
                else:
                    mn, mx = (x + w - (i + 1) * tread, y, z0), (x + w - i * tread, y + d, z1)
                box(f"{fl['id']}_stair{j}_{i}", mn, mx, mat, coll)

    def build_props(self, fl, e, coll):
        for j, p in enumerate(fl.get("props", [])):
            name = f"{fl['id']}_{p.get('name', 'prop')}_{j}"
            if p.get("kind") == "model":
                self.import_model(p, e, coll, name)
                continue
            z0 = e + 0.01 + p.get("z", 0.0)
            mat = self.mats.get(p.get("material", "wood_light"))
            if p.get("shape") == "round":  # elliptical prism inscribed in rect (toilet bowl, basin, shower head)
                x, y, w, d = p["rect"]
                n = 32
                ring = [(x + w / 2 + w / 2 * math.cos(2 * math.pi * i / n), y + d / 2 + d / 2 * math.sin(2 * math.pi * i / n))
                        for i in range(n)]
                z1 = z0 + p.get("h", 0.8)
                verts = [(px, py, z0) for px, py in ring] + [(px, py, z1) for px, py in ring]
                faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + \
                        [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
                mesh_object(name, verts, faces, mat, coll)
                continue
            rect_box(name, p["rect"], z0, z0 + p.get("h", 0.8), mat, coll)

    def import_model(self, p, e, coll, name):
        path = p["path"] if os.path.isabs(p["path"]) else os.path.join(self.spec_dir, p["path"])
        if not os.path.exists(path):
            print(f"[warn] model not found: {path}")
            return
        before = set(bpy.data.objects)
        ext = os.path.splitext(path)[1].lower()
        if ext in (".glb", ".gltf"):
            bpy.ops.import_scene.gltf(filepath=path)
        elif ext == ".fbx":
            bpy.ops.import_scene.fbx(filepath=path)
        elif ext == ".obj":
            bpy.ops.wm.obj_import(filepath=path)
        else:
            print(f"[warn] unsupported model format: {path}")
            return
        new = [o for o in bpy.data.objects if o not in before]
        root = bpy.data.objects.new(name, None)
        coll.objects.link(root)
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
            if o.parent is None:
                o.parent = root
            if self.mats.clay and o.type == "MESH":
                o.data.materials.clear()
                o.data.materials.append(self.mats.get("clay"))
        pos = p.get("pos", [0, 0, 0])
        root.location = (pos[0], pos[1], e + 0.01 + (pos[2] if len(pos) > 2 else 0))
        root.rotation_euler = (0, 0, math.radians(p.get("rot", 0)))
        root.scale = (p.get("scale", 1.0),) * 3

    # -- roof & site ------------------------------------------------------
    def build_roof(self, z):
        roof = self.spec.get("roof", {"kind": "flat"})
        if "parts" in roof:
            # Several roofs that overlap where they meet (e.g. an L of two hips): the higher
            # slopes hide the lower ones, which gives the valley without explicit geometry.
            base = {k: v for k, v in roof.items() if k != "parts"}
            top = z
            for part in roof["parts"]:
                self._build_roof(dict(base, **part), z)
                top = max(top, self.top_z)
            self.top_z = top
            return
        self._build_roof(roof, z)

    def _build_roof(self, roof, z):
        fp = roof.get("footprint") or self.footprint(self.floors[-1])
        x, y, w, d = fp
        s = self.defaults["slab"]
        kind = roof.get("kind", "flat")
        if kind == "flat":
            slab = rect_box("roof_slab", fp, z - s, z + 0.05, self.mats.get(roof.get("material", "concrete")), self.roof_coll)
            for j, v in enumerate(roof.get("voids", [])):
                rect = v["rect"] if isinstance(v, dict) else v
                cutter = rect_box(f"roof_void{j}", rect, z - s - 0.05, z + 0.1, None, self.cutters)
                add_boolean(slab, cutter)
            p = roof.get("parapet", 0.9)
            if p > 0:
                t = 0.15
                mat = self.mats.get(roof.get("parapet_material", "paint_white"))
                box("parapet_front", (x, y, z), (x + w, y + t, z + p), mat, self.roof_coll)
                box("parapet_back", (x, y + d - t, z), (x + w, y + d, z + p), mat, self.roof_coll)
                box("parapet_left", (x, y, z), (x + t, y + d, z + p), mat, self.roof_coll)
                box("parapet_right", (x + w - t, y, z), (x + w, y + d, z + p), mat, self.roof_coll)
            self.top_z = z + p
        elif kind == "gable":
            o = roof.get("overhang", 0.5)
            pitch = math.radians(roof.get("pitch_deg", 30))
            mat = self.mats.get(roof.get("material", "roof_tile"))
            rect_box("roof_slab", fp, z - s, z, self.mats.get("paint_white"), self.roof_coll)
            x0, y0, x1, y1 = x - o, y - o, x + w + o, y + d + o
            if roof.get("ridge", "y") == "y":  # ridge runs into the lot, slopes to the sides
                half = (x1 - x0) / 2
                rh = half * math.tan(pitch)
                verts = [(x0, y0, z), (x1, y0, z), (x0 + half, y0, z + rh),
                         (x0, y1, z), (x1, y1, z), (x0 + half, y1, z + rh)]
            else:  # ridge runs across the lot, slopes to front and back
                half = (y1 - y0) / 2
                rh = half * math.tan(pitch)
                verts = [(x0, y0, z), (x0, y1, z), (x0, y0 + half, z + rh),
                         (x1, y0, z), (x1, y1, z), (x1, y0 + half, z + rh)]
            faces = [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)]
            mesh_object("roof_gable", verts, faces, mat, self.roof_coll)
            self.top_z = z + rh
        elif kind == "hip":
            # Four slopes, ridge along the longer side (a pyramid when the plan is square).
            # overhang: one number, or {"front","back","left","right"} (e.g. a short back eave over an open-air court)
            o = roof.get("overhang", 0.8)
            od = o if isinstance(o, dict) else {}
            on = 0.8 if isinstance(o, dict) else o
            of, ob, ol, orr = (od.get(k, on) for k in ("front", "back", "left", "right"))
            pitch = math.radians(roof.get("pitch_deg", 25))
            mat = self.mats.get(roof.get("material", "roof_tile"))
            rect_box("roof_slab", fp, z - s, z, self.mats.get(roof.get("ceiling_material", "paint_white")), self.roof_coll)
            x0, y0, x1, y1 = x - ol, y - of, x + w + orr, y + d + ob
            xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
            if (x1 - x0) >= (y1 - y0):
                half = (y1 - y0) / 2
                r0, r1 = (min(x0 + half, xc), yc), (max(x1 - half, xc), yc)
            else:
                half = (x1 - x0) / 2
                r0, r1 = (xc, min(y0 + half, yc)), (xc, max(y1 - half, yc))
            rh = half * math.tan(pitch)
            e = roof.get("eave_thickness", 0.12)
            verts = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z),
                     (r0[0], r0[1], z + rh), (r1[0], r1[1], z + rh)]
            if (x1 - x0) >= (y1 - y0):
                faces = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (0, 3, 2, 1)]
            else:
                faces = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (0, 3, 2, 1)]
            mesh_object("roof_hip", verts, faces, mat, self.roof_coll)
            # Fascia band under the eaves gives the roof edge its visible thickness.
            fascia = self.mats.get(roof.get("fascia_material", "metal_dark"))
            box("fascia_front", (x0, y0, z - e), (x1, y0 + 0.04, z), fascia, self.roof_coll)
            box("fascia_back", (x0, y1 - 0.04, z - e), (x1, y1, z), fascia, self.roof_coll)
            box("fascia_left", (x0, y0, z - e), (x0 + 0.04, y1, z), fascia, self.roof_coll)
            box("fascia_right", (x1 - 0.04, y0, z - e), (x1, y1, z), fascia, self.roof_coll)
            box("soffit", (x0, y0, z - 0.02), (x1, y1, z), self.mats.get(roof.get("soffit_material", "wood_light")), self.roof_coll)
            self.top_z = z + rh
        else:
            print(f"[warn] unknown roof kind '{kind}'")

    def build_site(self):
        site = self.spec.get("site", {})
        W, D = self.lot["width"], self.lot["depth"]
        rect_box("ground", [-60, -60, 120 + W, 120 + D], -0.25, -0.15, self.mats.get(site.get("ground_material", "grass")), self.site)
        if site.get("street", True):
            rect_box("sidewalk", [-60, -3.0, 120 + W, 3.0], -0.15, -0.05, self.mats.get("concrete"), self.site)
            rect_box("street", [-60, -12.0, 120 + W, 9.0], -0.15, -0.14, self.mats.get("asphalt"), self.site)
        nb = site.get("neighbors")
        if nb:
            h = nb.get("height", 9.0)
            gap = nb.get("gap", 0.0)
            mat = self.mats.get(nb.get("material", "plaster_neighbor"))
            fp = self.footprint(self.floors[0])
            if nb.get("left", True):
                box("neighbor_left", (fp[0] - 10 - gap, 0, -0.15), (fp[0] - gap, D, h), mat, self.site)
            if nb.get("right", True):
                box("neighbor_right", (fp[0] + fp[2] + gap, 0, -0.15), (fp[0] + fp[2] + gap + 10, D, h), mat, self.site)
        # Existing buildings and yards around the house (not designed, only context).
        for j, c in enumerate(site.get("context", [])):
            name = f"context_{c.get('id', j)}"
            x, y, w, d = c["rect"]
            h = c.get("h", 0.0)
            if h <= 0:  # a yard / garden patch
                rect_box(name, c["rect"], -0.15, -0.135, self.mats.get(c.get("material", "grass")), self.site)
                continue
            rect_box(name, c["rect"], -0.15, h, self.mats.get(c.get("material", "plaster_neighbor")), self.site)
            if c.get("roof") == "hip":
                o = c.get("overhang", 0.5)
                hip_prism(f"{name}_roof", x - o, y - o, x + w + o, y + d + o, h,
                          math.radians(c.get("pitch_deg", 25)), self.mats.get(c.get("roof_material", "roof_tile")), self.site)


def hip_prism(name, x0, y0, x1, y1, z, pitch, mat, coll):
    """Solid hip roof over a rectangle, ridge along the longer side. Returns ridge height."""
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    along_x = (x1 - x0) >= (y1 - y0)
    half = (y1 - y0) / 2 if along_x else (x1 - x0) / 2
    if along_x:
        r0, r1 = (min(x0 + half, xc), yc), (max(x1 - half, xc), yc)
        faces = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (0, 3, 2, 1)]
    else:
        r0, r1 = (xc, min(y0 + half, yc)), (xc, max(y1 - half, yc))
        faces = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (0, 3, 2, 1)]
    rh = half * math.tan(pitch)
    verts = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z),
             (r0[0], r0[1], z + rh), (r1[0], r1[1], z + rh)]
    mesh_object(name, verts, faces, mat, coll)
    return rh


# ---------------------------------------------------------------- world, cameras, render

def compass_to_model(azimuth_deg, front):
    """Unit XY vector in model space for a compass heading (0=N, 90=E)."""
    facing = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SW": 225, "W": 270, "NW": 315}[front]
    theta = math.radians(azimuth_deg - (facing + 180))  # clockwise from +y
    return Vector((math.sin(theta), math.cos(theta), 0.0))


def setup_world(spec, clay):
    scene = bpy.context.scene
    r = spec.get("render", {})
    sun = r.get("sun", {"azimuth": 135, "elevation": 40})
    front = spec["lot"].get("front", "S")
    horiz = compass_to_model(sun["azimuth"], front)
    el = math.radians(sun["elevation"])
    to_sun = Vector((horiz.x * math.cos(el), horiz.y * math.cos(el), math.sin(el))).normalized()

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if clay:
        bg.inputs["Color"].default_value = (0.75, 0.8, 0.86, 1.0)
        bg.inputs["Strength"].default_value = 0.6
    else:
        sky = nt.nodes.new("ShaderNodeTexSky")
        for t in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
            try:
                sky.sky_type = t
                break
            except TypeError:
                continue
        try:
            sky.sun_disc = False
            sky.sun_elevation = el
            sky.sun_rotation = math.atan2(-to_sun.x, to_sun.y) % (2 * math.pi)
        except Exception:
            pass
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = r.get("sky_strength", 0.25)

    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = r.get("sun_strength", 3.0 if clay else 4.0)
    data.angle = math.radians(1.0)
    data.color = (1.0, 0.95, 0.88) if not clay else (1.0, 1.0, 1.0)
    sun_obj = bpy.data.objects.new("Sun", data)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()


def setup_render(spec, args):
    scene = bpy.context.scene
    r = spec.get("render", {})
    scene.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        scene.cycles.device = "GPU"
    except Exception as exc:
        print(f"[warn] GPU setup failed, using CPU: {exc}")
    default_samples = 64 if args.mode == "clay" else 256
    scene.cycles.samples = args.samples or r.get("samples", default_samples)
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    res = args.res or "x".join(str(v) for v in r.get("resolution", [1920, 1080]))
    w, h = (int(v) for v in res.lower().split("x"))
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = args.percent
    scene.render.image_settings.file_format = "PNG"
    for vt in ("AgX", "Filmic"):
        try:
            scene.view_settings.view_transform = vt
            break
        except TypeError:
            continue
    scene.view_settings.exposure = r.get("exposure", 0.0)


def make_camera(cid, frm, to, lens):
    data = bpy.data.cameras.new(cid)
    data.lens = lens
    data.clip_start = 0.05
    data.sensor_width = 36
    obj = bpy.data.objects.new(cid, data)
    bpy.context.scene.collection.objects.link(obj)
    place_camera(obj, frm, to)
    return obj


def place_camera(obj, frm, to):
    obj.location = Vector(frm)
    direction = Vector(to) - Vector(frm)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def auto_cameras(spec, top_z, builder):
    W, D = spec["lot"]["width"], spec["lot"]["depth"]
    dist = max(10.0, top_z * 1.6, W * 1.15)
    span = max(W, D)
    return [
        {"id": "_front", "lens": 24, "from": [W / 2, -dist, 1.6], "to": [W / 2, 0, top_z * 0.5]},
        {"id": "_aerial", "lens": 28, "from": [W / 2 + span * 0.9, -span * 1.15, top_z + span * 0.85],
         "to": [W / 2, D / 2, top_z * 0.4]},
    ]


def is_interior(spec, builder, point):
    x, y, z = point
    for fl in spec["floors"]:
        fx, fy, fw, fd = builder.footprint(fl)
        e = fl["_e"]
        if fx < x < fx + fw and fy < y < fy + fd and e < z < e + builder.floor_height(fl):
            for r in fl.get("rooms", []):
                rx, ry, rw, rd = r["rect"]
                if rx <= x <= rx + rw and ry <= y <= ry + rd:
                    return not r.get("outdoor", False)
            return True
    return False


def section_at(z):
    """Slice every mesh at height z and drop what is above (dollhouse views). Destructive: render these last."""
    import bmesh
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        inv = o.matrix_world.inverted()
        cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=inv @ Vector((0, 0, z)),
                                     plane_no=(inv.to_3x3() @ Vector((0, 0, 1))).normalized(), clear_outer=True)
        edges = [g for g in cut["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
        if edges:
            bmesh.ops.holes_fill(bm, edges=edges)
        bm.to_mesh(o.data)
        bm.free()


def render_to(path):
    scene = bpy.context.scene
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[render] {path}")


def main():
    args = parse_args()
    with open(args.spec) as f:
        spec = json.load(f)
    os.makedirs(args.out, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    clay = args.mode == "clay"
    mats = Materials(spec.get("materials"), clay)
    builder = HouseBuilder(spec, mats, os.path.dirname(os.path.abspath(args.spec)))
    builder.build()
    setup_world(spec, clay)
    setup_render(spec, args)

    cams = auto_cameras(spec, builder.top_z, builder) + spec.get("cameras", [])
    cam_objs = {}
    for c in cams:
        cam_objs[c["id"]] = (make_camera(c["id"], c["from"], c["to"], c.get("lens", 24)), c)

    if args.save_blend:
        os.makedirs(os.path.dirname(os.path.abspath(args.save_blend)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.save_blend))
        print(f"[blend] {args.save_blend}")
    if args.no_render:
        return

    scene = bpy.context.scene
    if args.cameras != "none":
        wanted = list(cam_objs) if args.cameras == "all" else args.cameras.split(",")
        wanted.sort(key=lambda c: "section" in cam_objs.get(c, (None, {}))[1])
        for cid in wanted:
            if cid not in cam_objs:
                print(f"[warn] no camera '{cid}'")
                continue
            obj, c = cam_objs[cid]
            scene.camera = obj
            if "section" in c:  # height above the ground floor
                builder.roof_coll.hide_render = True
                section_at(spec["floors"][0]["_e"] + c["section"])
            base = spec.get("render", {}).get("exposure", 0.0)
            interior = is_interior(spec, builder, c["from"])
            default_boost = (2.5 if args.mode == "clay" else 1.0) if interior else 0.0
            scene.view_settings.exposure = c.get("exposure", base + default_boost)
            if args.keyframes and "end" in c:
                place_camera(obj, c["from"], c["to"])
                render_to(os.path.join(args.out, f"{cid}__start.png"))
                end = c["end"]
                place_camera(obj, end.get("from", c["from"]), end.get("to", c["to"]))
                if "lens" in end:
                    obj.data.lens = end["lens"]
                render_to(os.path.join(args.out, f"{cid}__end.png"))
                place_camera(obj, c["from"], c["to"])
                obj.data.lens = c.get("lens", 24)
            else:
                render_to(os.path.join(args.out, f"{cid}.png"))

    if args.cutaway:
        scene.view_settings.exposure = spec.get("render", {}).get("exposure", 0.0)
        W, D = spec["lot"]["width"], spec["lot"]["depth"]
        span = max(W, D)
        for nbo in ("neighbor_left", "neighbor_right"):
            if nbo in bpy.data.objects:
                bpy.data.objects[nbo].hide_render = True
        floors = spec["floors"]
        for i, fl in enumerate(floors):
            for coll in [builder.roof_coll] + [builder.floor_colls[f["id"]] for f in floors[i + 1:]]:
                coll.hide_render = True
            for coll in [builder.floor_colls[f["id"]] for f in floors[: i + 1]]:
                coll.hide_render = False
            e = fl["_e"]
            cam = make_camera(f"_cutaway_{fl['id']}", [W / 2 - span * 0.55, -span * 0.6, e + span * 1.3],
                              [W / 2, D / 2, e], 28)
            scene.camera = cam
            render_to(os.path.join(args.out, f"cutaway-{fl['id']}.png"))
        builder.roof_coll.hide_render = False


if __name__ == "__main__":
    main()
