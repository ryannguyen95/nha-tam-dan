#!/usr/bin/env python3
"""Describe what a camera sees, from house.json, as an exact brief for an image model.

For each view: the room the camera stands in (size, ceiling), every labelled prop in frame
(left/centre/right, near/far, real size, grouped counts), every opening in frame (kind, size,
panes, sill) and what lies BEHIND it (which room, or outside). Image models only see a 2D
blockout and guess the rest; this brief removes the guessing.

    python3 view_brief.py --spec output/version4/house.json --cameras s04b-kitchen-dining,s05-passage
    python3 view_brief.py --spec ... --cameras all --out output/version4/07-stills/briefs.md

Names: a prop or room is described by its `ai` field (English, optional), else its `label`
or `name`. Props with neither `ai` nor `label` are skipped (rods, backs, helpers); set
`"ai": "..."` on the ones the image model must get right.
"""
import argparse
import json
import math
import re

SIDE = ("left", "centre-left", "centre", "centre-right", "right")


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def norm(a):
    n = math.sqrt(dot(a, a)) or 1.0
    return [v / n for v in a]


class Cam:
    def __init__(self, c, res):
        self.p = c["from"]
        self.f = norm(sub(c["to"], c["from"]))
        self.r = norm(cross(self.f, [0, 0, 1]))
        self.u = cross(self.r, self.f)
        self.tx = 18.0 / c.get("lens", 24)  # Blender sensor 36 mm, horizontal fit
        self.ty = self.tx * res[1] / res[0]

    def project(self, q):
        d = sub(q, self.p)
        z = dot(d, self.f)
        if z <= 0.15:
            return None
        return dot(d, self.r) / z / self.tx, dot(d, self.u) / z / self.ty, z

    def in_frame(self, q, margin=1.0):
        pr = self.project(q)
        return pr is not None and abs(pr[0]) <= margin and abs(pr[1]) <= margin


def side_word(x):
    return SIDE[min(4, max(0, int((x + 1) / 2 * 5)))]


def depth_word(z):
    return "foreground" if z < 2.5 else ("middle" if z < 5.0 else "background")


def seg_hit(p, q, a, b):
    """2D segment intersection; returns t along a->b or None."""
    d1 = (q[0] - p[0], q[1] - p[1])
    d2 = (b[0] - a[0], b[1] - a[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9:
        return None
    w = (a[0] - p[0], a[1] - p[1])
    s = (w[0] * d2[1] - w[1] * d2[0]) / den
    t = (w[0] * d1[1] - w[1] * d1[0]) / den
    if 1e-4 < s < 1 - 1e-4 and 0 <= t <= 1:
        return t
    return None


def find_room(fl, x, y):
    for r in fl.get("rooms", []):
        rx, ry, rw, rd = r["rect"]
        if rx <= x <= rx + rw and ry <= y <= ry + rd:
            return r
    return None


def room_word(r):
    return r.get("ai") or r.get("name") or r["id"]


def describe(spec, cid):
    cams = {c["id"]: c for c in spec["cameras"]}
    c = cams[cid]
    res = spec.get("render", {}).get("resolution", [1920, 1080])
    cam = Cam(c, res)
    fl = spec["floors"][0]
    for f in spec["floors"]:  # the floor the eye is on
        if f["elevation"] <= c["from"][2] <= f["elevation"] + f["height"] + 0.5:
            fl = f
    e, H = fl["elevation"], fl["height"]
    walls = {w["id"]: w for w in fl.get("walls", [])}
    ops = fl.get("openings", [])
    here = find_room(fl, c["from"][0], c["from"][1])

    def blocked(q):
        """Is the straight line camera->q stopped by a solid part of a wall? Returns
        (blocked, opening it passes through or None)."""
        p2, q2 = c["from"][:2], q[:2]
        through = None
        for w in walls.values():
            t = seg_hit(p2, q2, w["a"], w["b"])
            if t is None:
                continue
            L = math.dist(w["a"], w["b"])
            along = t * L
            hit = None
            for o in ops:
                if o["wall"] == w["id"] and o["at"] <= along <= o["at"] + o["width"]:
                    hit = o
            if hit is None or hit["kind"] in ("door",):
                return True, None
            through = hit
        return False, through

    lines = []
    if here:
        rx, ry, rw, rd = here["rect"]
        lines.append(f"Camera stands in the {room_word(here)}: the room is {min(rw, rd):g} m × "
                     f"{max(rw, rd):g} m, ceiling {H:g} m. Eye height "
                     f"{c['from'][2] - e:.2f} m, lens {c.get('lens', 24)} mm (wide).")
    else:
        lines.append(f"Exterior view, lens {c.get('lens', 24)} mm. The house is "
                     f"{spec['lot']['width']:g} m wide and {spec['lot']['depth']:g} m deep, single storey.")
        if spec.get("roof", {}).get("ai"):
            lines.append(f"Roof: {spec['roof']['ai']}.")
        if spec.get("facade_ai"):
            lines.append(f"Facade: {spec['facade_ai']}.")

    # props
    groups = {}
    for pr in fl.get("props", []):
        word = pr.get("ai") or pr.get("label")
        if not word:
            continue
        x, y, w, d = pr["rect"]
        z0 = e + pr.get("z", 0)
        h = pr.get("h", 0.5)
        pts = [[x + a * w, y + b * d, z0 + k * h] for a in (0, .5, 1) for b in (0, .5, 1) for k in (0, .5, 1)]
        vis = [q for q in pts if cam.in_frame(q, 1.02)]
        if not vis:
            continue
        seen = [blocked(q) for q in vis]
        open_ = [s for s in seen if not s[0]]
        if not open_:
            continue
        via = next((s[1] for s in open_ if s[1]), None)
        if here is None and all(s[1] for s in open_):
            continue  # exterior view: furniture behind the glass is not worth listing
        cx, cy, cz = cam.project([x + w / 2, y + d / 2, z0 + h / 2]) or cam.project(vis[0])
        key = re.sub(r"\d+$", "", pr["name"])
        g = groups.setdefault(key, {"word": word, "n": 0, "xs": [], "zs": [], "size": (w, d, h), "via": via,
                                    "z": pr.get("z", 0), "finish": pr.get("finish")})
        g["n"] += 1
        g["xs"].append(cx)
        g["zs"].append(cz)
    items = sorted(groups.values(), key=lambda g: sum(g["xs"]) / len(g["xs"]))
    if items:
        lines.append("In frame, left to right (keep every one, same place, same size):")
        for g in items:
            w, d, h = g["size"]
            n = f"{g['n']} × " if g["n"] > 1 else ""
            x = sum(g["xs"]) / len(g["xs"])
            z = min(g["zs"])
            via = ""
            if g["via"] is not None:
                via = " (seen through the glass)"
            hung = f", bottom edge {g['z']:g} m above the floor" if g["z"] > 0.05 else ""
            fin = f". Finish: {g['finish']}" if g["finish"] else ""
            lines.append(f"- {n}{g['word']}, {max(w, d):.2f} × {min(w, d):.2f} m, {h:.2f} m high{hung}; "
                         f"{side_word(x)}, {depth_word(z)}{via}{fin}")

    # openings
    ol = []
    for o in ops:
        w = walls.get(o["wall"])
        if not w:
            continue
        a, b = w["a"], w["b"]
        W, D = spec["lot"]["width"], spec["lot"]["depth"]
        on_edge = (a[0] == b[0] and a[0] in (0, W)) or (a[1] == b[1] and a[1] in (0, D))
        if here is None and not on_edge:
            continue  # exterior view: only openings in the outer walls
        L = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        mid = o["at"] + o["width"] / 2
        sill = o.get("sill", 0.0)
        oh = o.get("height", 2.1)
        cxy = [a[0] + ux * mid, a[1] + uy * mid]
        pts = [[a[0] + ux * s, a[1] + uy * s, e + zz] for s in (o["at"] + .05, mid, o["at"] + o["width"] - .05)
               for zz in (sill + .05, sill + oh / 2, sill + oh - .05)]
        vis = [q for q in pts if cam.in_frame(q, 1.0)]
        if not vis:
            continue
        # visible if the line to it is not blocked before reaching this wall
        ok = False
        for q in vis:
            nudge = [q[0] + (c["from"][0] - q[0]) * 0.02, q[1] + (c["from"][1] - q[1]) * 0.02, q[2]]
            bl, via = blocked(nudge)
            if not bl and (via is None or (here is not None and via["kind"] in ("window", "glass_door", "opening"))):
                ok = True
                break
        if not ok:
            continue
        nx, ny = -uy, ux
        side = 1 if (cxy[0] - c["from"][0]) * nx + (cxy[1] - c["from"][1]) * ny > 0 else -1
        bx, by = cxy[0] + nx * side * 0.4, cxy[1] + ny * side * 0.4
        r = find_room(fl, bx, by)
        if r is not None and r is here:
            r = find_room(fl, cxy[0] - nx * side * 0.4, cxy[1] - ny * side * 0.4)
        if here is None:
            beyond = f"inside: {room_word(r)}" if r else "inside the house"
        elif r is None:
            beyond = "OUTSIDE (garden / yard, ground level)"
        else:
            beyond = room_word(r)
        panes = o.get("mullions", 0) + 1
        kind = {"window": "window", "glass_door": "glass door", "door": "solid door",
                "sliding_door": "sliding door", "opening": "open doorway"}.get(o["kind"], o["kind"])
        sx = cam.project([cxy[0], cxy[1], e + sill + oh / 2])
        pos = f"{side_word(sx[0])}, {depth_word(sx[2])}" if sx else "edge of frame"
        if here is not None:  # which wall of the room it is in, as seen from the camera
            dx, dy = c["to"][0] - c["from"][0], c["to"][1] - c["from"][1]
            dl = math.hypot(dx, dy) or 1
            dx, dy = dx / dl, dy / dl
            par = abs(dx * ux + dy * uy)  # 1 = wall runs along the view direction
            lat = (cxy[0] - c["from"][0]) * dy - (cxy[1] - c["from"][1]) * dx  # >0: right of the view axis
            if par < 0.45:
                pos += "; in the FAR wall, facing the camera"
            elif par > 0.75:
                pos += (f"; in the {'right' if lat > 0 else 'left'} SIDE wall (seen at a steep angle; "
                        "do NOT move it into the far wall)")
            else:
                pos += f"; in the {'right' if lat > 0 else 'left'} wall, seen at an angle"
        size = f"{o['width']:g} m wide × {oh:g} m tall"
        if sill > 0.1:
            size += f", sill {sill:g} m above the floor (not floor-to-ceiling)"
        rows = o.get("transoms", 0) + 1
        glass = ""
        if o["kind"] in ("window", "glass_door"):
            glass = (f", black frame divided into a {panes} × {rows} grid" if rows > 1
                     else f", {panes} glass panes side by side")
        ol.append((sx[0] if sx else 0, f"- {kind}, {size}{glass}; {pos}. Behind it: {beyond}."))
    if ol:
        ol.sort()
        lines.append("Openings in frame (exact count, size and what is behind each):")
        lines += [t for _, t in ol]
        counts = {}
        for _, t in ol:
            k = t[2:].split(",")[0]
            counts[k] = counts.get(k, 0) + 1
        lines.append("Exactly " + ", ".join(f"{n} {k}{'s' if n > 1 else ''}" for k, n in counts.items())
                     + " in this view: do not add, remove, merge or resize any.")
    # neighbouring / existing buildings on the site
    for ctx in spec.get("site", {}).get("context", []):
        if ctx.get("h", 0) <= 0:
            continue
        x, y, w, d = ctx["rect"]
        pts = [[x + a * w, y + b * d, k * ctx["h"]] for a in (0, .5, 1) for b in (0, .5, 1) for k in (.2, .8)]
        vis = [q for q in pts if cam.in_frame(q, 1.0)]
        if vis:
            pr = cam.project(vis[len(vis) // 2])
            lines.append(f"Also in frame: {ctx.get('ai') or ctx.get('name')} "
                         f"({max(w, d):g} × {min(w, d):g} m, {ctx['h']:g} m high), {side_word(pr[0])}, "
                         f"{depth_word(pr[2])}. Keep it, separate from the new house.")
    for n in c.get("ai_notes", []):
        lines.append(f"Note: {n}")
    return f"### {cid}\n\n" + "\n".join(lines) + "\n", here is not None


def matrix(spec, ids):
    """Which views show which item: tells the reviewer which images to compare for consistency."""
    seen = {}
    for i in ids:
        brief, _ = describe(spec, i)
        for ln in brief.splitlines():
            if not ln.startswith("- "):
                continue
            name = re.sub(r"^- (\d+ × )?", "", ln).split(",")[0].split(";")[0].strip()
            name = re.sub(r" \(.*", "", name)
            seen.setdefault(name, []).append(i)
    rows = ["| Item | Views | Count |", "|---|---|---|"]
    for name, v in sorted(seen.items(), key=lambda kv: -len(set(kv[1]))):
        u = sorted(set(v), key=ids.index)
        rows.append(f"| {name} | {', '.join(u)} | {len(u)} |")
    return "\n".join(rows) + "\n"


INTRO = ("Image 1 is an accurate 3D blockout of a real house design. Keep its camera angle, walls, "
         "openings and furniture positions EXACTLY. The boxes are placeholders: redesign each one as real, "
         "detailed furniture. Do not copy box shapes.")
OUTRO = ("You may freely design decor, plants, art and small objects, as long as the layout, counts, sizes "
         "and finishes above stay true. Photorealistic {kind} photography, 16:9, same framing as Image 1. "
         "No people, no text, no watermark.")


def prompt(spec, cid, brief, interior, refs, anchor):
    """Wrap a brief into the full Gemini prompt. refs: [(file, what)], anchor: (id, file) or None."""
    imgs = [f"Image 1 ({cid}.png) is an accurate 3D blockout of a real house design."]
    text = [INTRO]
    n = 2
    for f, what in refs:
        text.append(f"Image {n} ({f}) is the {what}.")
        imgs.append(f"Image {n}: {f}")
        n += 1
    if anchor and anchor[0] != cid:
        text.append(f"Image {n} ({anchor[1]}) is an already approved render of this SAME house. Every item, "
                    "material and finish that appears in both images must look identical (same sofa, same "
                    "cabinets, same floor, same lighting and colour grade). Do not copy its camera angle.")
        imgs.append(f"Image {n}: {anchor[1]} (approved anchor)")
    body = brief.split("\n", 2)[2].strip()  # drop the "### id" heading
    design = spec.get("design_ai", {}).get("interior" if interior else "exterior", [])
    out = [f"### {cid}", "", "Upload, in this order: " + "; ".join(["Image 1: 06-views/" + cid + ".png"] + imgs[1:]) + ".",
           "", "```text", " ".join(text), "", body]
    if design:
        out += ["", "Design language of the whole house (identical in every view):"] + [f"- {x}" for x in design]
    out += ["", OUTRO.format(kind="interior design" if interior else "architectural"), "```", ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--cameras", default="all")
    ap.add_argument("--out")
    ap.add_argument("--matrix", action="store_true",
                    help="print which views show which item (for the cross-view consistency check)")
    ap.add_argument("--prompts", action="store_true",
                    help="write the full Gemini prompt per view instead of the bare brief")
    ap.add_argument("--ref", action="append", default=[],
                    help="reference image as 'file:what it is', in upload order after the view")
    ap.add_argument("--anchor", action="append", default=[],
                    help="'view-id:file' of an approved still; interior anchor first, exterior anchor second")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    ids = [c["id"] for c in spec["cameras"]] if a.cameras == "all" else a.cameras.split(",")
    if a.matrix:
        txt = matrix(spec, ids)
        if a.out:
            open(a.out, "w").write(txt)
        print(txt)
        return
    refs = [tuple(r.split(":", 1)) for r in a.ref]
    anchors = [tuple(x.split(":", 1)) for x in a.anchor]
    parts = []
    for i in ids:
        brief, interior = describe(spec, i)
        if not a.prompts:
            parts.append(brief)
            continue
        anc = [x for x in anchors if (x[0] in ids) and describe(spec, x[0])[1] == interior]
        parts.append(prompt(spec, i, brief, interior, refs, anc[0] if anc else None))
    txt = "\n".join(parts)
    if a.out:
        open(a.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
