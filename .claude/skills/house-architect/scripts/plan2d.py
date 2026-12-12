#!/usr/bin/env python3
"""Draw 2D floor plans from house.json and validate the design.

  python3 plan2d.py --spec output/version1/house.json --out output/version1/03-floorplan

Writes plan-<floor>.svg + .png per floor and areas.md (room schedule + checks).
Exit code 1 when there are errors (broken references, impossible geometry).
Standard library only; PNG export uses rsvg-convert (falls back to ImageMagick).
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys

PX = 60  # pixels per meter
MARGIN = 110
ROOM_COLORS = ["#f4efe6", "#e9f0f4", "#eef3e8", "#f6ece8", "#efeaf4", "#f3f1e4", "#e8f2f1"]
LABELS = {
    "en": {"floor_area": "Floor area", "rooms": "Rooms", "total": "Total", "up": "UP", "void": "VOID",
           "north": "N", "scale": "1 m", "room": "Room", "size": "Size", "area": "Area",
           "drawn": "Drawn to scale: 1 m = {px} px.", "street": "STREET", "report": "areas & checks",
           "checks": "Checks", "ok": "no issues found", "in": "in", "incl": "incl.", "counted": "counted in {p}",
           "op_title": "Openings", "op_cols": ["Tag", "Type", "W × H", "Sill", "Panes", "Between"],
           "pr_title": "Cabinets & fixtures", "pr_cols": ["Item", "Qty", "L × D × H", "From floor", "Room"],
           "kinds": {"window": "Window", "glass_door": "Glass door", "door": "Door", "sliding_door": "Sliding door",
                     "opening": "Opening", "garage": "Garage door"}, "door_tag": "D", "win_tag": "W",
           "outside": "outside", "dashed": "dashed = mounted overhead"},
    "vi": {"floor_area": "Diện tích sàn", "rooms": "Phòng", "total": "Tổng", "up": "LÊN", "void": "THÔNG TẦNG",
           "north": "B", "scale": "1 m", "room": "Phòng", "size": "Kích thước", "area": "Diện tích",
           "drawn": "Vẽ đúng tỉ lệ: 1 m = {px} px.", "street": "MẶT ĐƯỜNG", "report": "diện tích & kiểm tra",
           "checks": "Kiểm tra", "ok": "không có lỗi", "in": "trong", "incl": "gồm", "counted": "đã tính trong {p}",
           "op_title": "Bảng cửa", "op_cols": ["Mã", "Loại", "Rộng × Cao", "Bậu", "Số ô", "Giữa"],
           "pr_title": "Bảng tủ & thiết bị", "pr_cols": ["Hạng mục", "SL", "Dài × Sâu × Cao", "Cách sàn", "Phòng"],
           "kinds": {"window": "Cửa sổ", "glass_door": "Cửa kính", "door": "Cửa đi", "sliding_door": "Cửa trượt",
                     "opening": "Lối mở", "garage": "Cửa cuốn"}, "door_tag": "C", "win_tag": "S",
           "outside": "ngoài nhà", "dashed": "nét đứt = treo trên cao"},
}


def room_at(fl, x, y):
    for r in fl.get("rooms", []):
        rx, ry, rw, rd = r["rect"]
        if r.get("kind") != "void" and rx <= x <= rx + rw and ry <= y <= ry + rd:
            return r
    return None


def opening_schedule(fl, L):
    """Tag every opening (C1/S1… or the opening's own `tag`) and describe it.
    Returns [(opening, tag, [cells])] in the order of fl['openings']."""
    walls = {w["id"]: w for w in fl.get("walls", [])}
    n = {"d": 0, "w": 0}
    rows = []
    for o in fl.get("openings", []):
        w = walls.get(o["wall"])
        if not w:
            continue
        win = o["kind"] == "window"
        n["w" if win else "d"] += 1
        tag = o.get("tag") or f"{L['win_tag'] if win else L['door_tag']}{n['w' if win else 'd']}"
        a, b = w["a"], w["b"]
        Lw = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / Lw, (b[1] - a[1]) / Lw
        m = o["at"] + o["width"] / 2
        cx, cy = a[0] + ux * m, a[1] + uy * m
        sides = []
        for sgn in (1, -1):
            r = room_at(fl, cx - uy * 0.3 * sgn, cy + ux * 0.3 * sgn)
            sides.append(r.get("name", r["id"]) if r else L["outside"])
        h = o.get("height", 2.1)
        sill = o.get("sill", 0)
        panes = ""
        if o["kind"] in ("window", "glass_door"):
            cols, rws = o.get("mullions", 0) + 1, o.get("transoms", 0) + 1
            panes = f"{cols} × {rws}" if rws > 1 else f"{cols}"
        cells = [tag, L["kinds"].get(o["kind"], o["kind"]), f"{o['width']:g} × {h:g} m",
                 f"{sill:g} m" if sill else "—", panes or "—", " / ".join(sides)]
        rows.append((o, tag, cells))
    return rows


def prop_schedule(fl, L):
    """Labelled props grouped by name stem: size, height above the floor, room."""
    import re
    groups = {}
    for p in fl.get("props", []):
        if "rect" not in p or not (p.get("label") or p.get("schedule")):
            continue
        x, y, w, d = p["rect"]
        key = re.sub(r"\d+$", "", p["name"])
        r = room_at(fl, x + w / 2, y + d / 2)
        g = groups.setdefault(key, {"name": p.get("schedule") or p["label"], "n": 0, "p": p, "rooms": []})
        g["n"] += 1
        rn = r.get("name", r["id"]) if r else L["outside"]
        if rn not in g["rooms"]:
            g["rooms"].append(rn)
    rows = []
    for g in groups.values():
        p = g["p"]
        x, y, w, d = p["rect"]
        z = p.get("z", 0)
        rows.append([g["name"], str(g["n"]), f"{max(w, d):g} × {min(w, d):g} × {p.get('h', 0.5):g} m",
                     f"{z:g} m" if z > 0 else "—", ", ".join(g["rooms"])])
    return rows


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return out + ["| " + " | ".join(c.replace("|", "/") for c in r) + " |" for r in rows]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Plan:
    def __init__(self, spec, fl, lang):
        self.spec, self.fl, self.L = spec, fl, LABELS.get(lang, LABELS["en"])
        self.W, self.D = spec["lot"]["width"], spec["lot"]["depth"]
        self.defaults = {"wall_thickness": 0.2, "interior_wall_thickness": 0.1, "floor_height": 3.4,
                         **spec.get("defaults", {})}
        # Drawing bounds: the lot plus any context (existing buildings, yards) around it.
        ctx = [c["rect"] for c in spec.get("site", {}).get("context", [])]
        self.bx0 = min([0.0] + [r[0] for r in ctx])
        self.by0 = min([0.0] + [r[1] for r in ctx])
        self.bx1 = max([self.W] + [r[0] + r[2] for r in ctx])
        self.by1 = max([self.D] + [r[1] + r[3] for r in ctx])
        self.width_px = int((self.bx1 - self.bx0) * PX + 2 * MARGIN + 260)
        self.height_px = int((self.by1 - self.by0) * PX + 2 * MARGIN + 60)
        self.draw_w = self.width_px  # north arrow and scale bar stay beside the drawing
        self.ops = opening_schedule(fl, self.L)
        self.tags = {id(o): t for o, t, _ in self.ops}
        self.props = prop_schedule(fl, self.L)
        self.schedule = spec.get("plan", {}).get("schedules", True)
        if self.schedule:
            self.tx0 = self.width_px - 60
            self.width_px += 690
            need = 120 + 26 * (len(self.ops) + len(self.props)) + 140
            self.height_px = max(self.height_px, need)
        self.out = []

    # model (x right, y into lot) -> svg (front of the lot at the bottom)
    def X(self, x):
        return MARGIN + (x - self.bx0) * PX

    def Y(self, y):
        return MARGIN + 40 + (self.by1 - y) * PX

    def wall_t(self, w):
        if "t" in w:
            return w["t"]
        return self.defaults["interior_wall_thickness"] if w.get("kind") == "interior" else self.defaults["wall_thickness"]

    def add(self, s):
        self.out.append(s)

    def poly(self, pts, fill, stroke="none", sw=0, extra=""):
        p = " ".join(f"{self.X(x):.1f},{self.Y(y):.1f}" for x, y in pts)
        self.add(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def line(self, a, b, stroke="#222", sw=1.5, extra=""):
        self.add(f'<line x1="{self.X(a[0]):.1f}" y1="{self.Y(a[1]):.1f}" x2="{self.X(b[0]):.1f}" '
                 f'y2="{self.Y(b[1]):.1f}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def text(self, x, y, s, size=13, weight="normal", anchor="middle", color="#222", raw=False):
        X, Y = (x, y) if raw else (self.X(x), self.Y(y))
        self.add(f'<text x="{X:.1f}" y="{Y:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="{size}" '
                 f'font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{esc(s)}</text>')

    def draw(self):
        fl = self.fl
        self.add(f'<rect width="100%" height="100%" fill="#ffffff"/>')
        title = f'{self.spec.get("project", "")} — {fl.get("name", fl["id"])}'
        self.text(MARGIN, 64, self.L["drawn"].format(px=PX), size=12,
                  anchor="start", color="#777", raw=True)
        self.text(MARGIN, 40, title, size=22, weight="bold", anchor="start", raw=True)
        # lot outline
        self.poly([(0, 0), (self.W, 0), (self.W, self.D), (0, self.D)], "none", "#bbb", 1, 'stroke-dasharray="6,4"')
        # context around the house (not part of the design)
        for c in self.spec.get("site", {}).get("context", []):
            x, y, w, d = c["rect"]
            built = c.get("h", 0) > 0
            self.poly([(x, y), (x + w, y), (x + w, y + d), (x, y + d)], "#ececec" if built else "#f3f7ee",
                      "#999", 1, 'stroke-dasharray="6,4"')
            if built:
                self.line((x, y), (x + w, y + d), "#c8c8c8", 1)
                self.line((x, y + d), (x + w, y), "#c8c8c8", 1)
            self.text(x + w / 2, y + d / 2, c.get("name", c.get("id", "")), size=13, color="#777", weight="bold")
            if c.get("note"):
                self.text(x + w / 2, y + d / 2 - 0.35, c["note"], size=11, color="#999")
        # rooms
        for i, r in enumerate(fl.get("rooms", [])):
            x, y, w, d = r["rect"]
            fill = "#dfe9ef" if r.get("outdoor") else ROOM_COLORS[i % len(ROOM_COLORS)]
            if r.get("kind") == "void":
                fill = "none"
            self.poly([(x, y), (x + w, y), (x + w, y + d), (x, y + d)], fill)
        for v in fl.get("voids", []):
            x, y, w, d = v["rect"] if isinstance(v, dict) else v
            self.poly([(x, y), (x + w, y), (x + w, y + d), (x, y + d)], "none", "#888", 1, 'stroke-dasharray="4,3"')
            self.line((x, y), (x + w, y + d), "#999", 1)
            self.line((x, y + d), (x + w, y), "#999", 1)
        # props
        for p in fl.get("props", []):
            if "rect" in p and p.get("plan", True):  # plan: false = 3D only (e.g. a rack hung above a counter)
                x, y, w, d = p["rect"]
                if p.get("z", 0) >= 1.2:  # mounted overhead (upper cabinets, racks): dashed outline, label at the top
                    self.poly([(x, y), (x + w, y), (x + w, y + d), (x, y + d)], "none", "#7a7a7a", 1.2,
                              'stroke-dasharray="5,3"')
                    if p.get("label"):
                        # label just below the floor piece it hangs over (or inside its own outline)
                        ly = y + d - 0.2
                        for q in fl.get("props", []):
                            if q is not p and "rect" in q and q.get("z", 0) < 1.2 and overlap(q["rect"], p["rect"]):
                                ly = min(ly, q["rect"][1] - 0.22)
                        self.text(x + w / 2, ly, f'{p["label"]} (h {p["z"]:g}–{p["z"] + p.get("h", 0):g} m)',
                                  size=9, color="#7a7a7a")
                    continue
                if p.get("shape") == "round":
                    ring = [(x + w / 2 + w / 2 * math.cos(math.pi * i / 16), y + d / 2 + d / 2 * math.sin(math.pi * i / 16))
                            for i in range(32)]
                    self.poly(ring, "#ffffff", "#9a9a9a", 1)
                else:
                    self.poly([(x, y), (x + w, y), (x + w, y + d), (x, y + d)], "#ffffff", "#9a9a9a", 1)
                if p.get("label") and self.spec.get("plan", {}).get("prop_heights"):
                    p = {**p, "sub": [f"{max(w, d):g} × {min(w, d):g} × {p.get('h', 0.5):g} m"] + (
                        [p["note"]] if isinstance(p.get("note"), str) else p.get("note", []))}
                if p.get("label"):
                    if w < 0.9 and d > w:  # narrow, deep piece (wardrobe on a side wall): vertical label
                        sub = p.get("sub", [])
                        sub = [sub] if isinstance(sub, str) else sub
                        x0 = x + w / 2 + 0.07 - 0.12 * len(sub)  # centre the block of lines
                        for i, line in enumerate([p["label"]] + sub):
                            X, Y = self.X(x0 + 0.25 * i), self.Y(y + d / 2)
                            self.add(f'<text x="{X:.1f}" y="{Y:.1f}" font-family="Helvetica, Arial, sans-serif" '
                                     f'font-size="{10 if i == 0 else 9}" text-anchor="middle" fill="#8a8a8a" '
                                     f'transform="rotate(-90 {X:.1f} {Y:.1f})">{esc(line)}</text>')
                    else:
                        sub = p.get("sub", [])
                        sub = [sub] if isinstance(sub, str) else sub
                        y0 = y + d / 2 - 0.07 + 0.12 * len(sub)  # centre the block of lines
                        self.text(x + w / 2, y0, p["label"], size=10, color="#8a8a8a")
                        for i, line in enumerate(sub, 1):  # optional extra lines, e.g. size and area
                            self.text(x + w / 2, y0 - 0.25 * i, line, size=9, color="#8a8a8a")
        # stairs
        for s in fl.get("stairs", []):
            self.draw_stair(s)
        # walls + openings
        openings = {}
        for o in fl.get("openings", []):
            openings.setdefault(o["wall"], []).append(o)
        for w in fl.get("walls", []):
            self.draw_wall(w, sorted(openings.get(w["id"], []), key=lambda o: o["at"]))
        # room labels on top
        for r in fl.get("rooms", []):
            x, y, w, d = r["rect"]
            cx, cy = r.get("label_at", (x + w / 2, y + d / 2))
            name = r.get("name", r["id"])
            if r.get("kind") == "void":
                self.text(cx, cy, name, size=12, color="#777")
                continue
            if r.get("show_label") is False:  # too small to label (e.g. built-in closets); props carry the label
                continue
            self.text(cx, cy + 0.05, name, size=14, weight="bold")
            # Show the gross area (w × d) so the numbers add up; name nested rooms it already includes.
            nested = [c for c in fl.get("rooms", []) if c.get("within") == r["id"]]
            if min(w, d) < 2.2 and max(w, d) < 3:  # small room: size and area on two short lines
                self.text(cx, cy - 0.3, f"{w:g} × {d:g} m", size=11, color="#555")
                self.text(cx, cy - 0.6, f"{w * d:.1f} m²", size=11, color="#555")
            else:
                self.text(cx, cy - 0.3, f"{w:g} × {d:g} m · {w * d:.1f} m²", size=11, color="#555")
            if nested:
                parts = ", ".join(f"{c.get('name', c['id'])} {c['rect'][2] * c['rect'][3]:.1f} m²" for c in nested)
                self.text(cx, cy - 0.6, f"({self.L['incl']} {parts})", size=10, color="#888")
        if self.spec.get("plan", {}).get("room_dimensions", False):  # client prefers the centre "w × d" label only
            for r in fl.get("rooms", []):
                if r.get("kind") != "void":
                    self.draw_room_dims(r)
        if self.schedule:
            self.draw_tags()
            self.draw_tables()
        self.draw_dimensions()
        self.draw_north()
        self.draw_scale()
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width_px}" height="{self.height_px}" '
                f'viewBox="0 0 {self.width_px} {self.height_px}">' + "".join(self.out) + "</svg>")

    def draw_wall(self, w, ops):
        a, b = w["a"], w["b"]
        t = self.wall_t(w)
        L = math.dist(a, b)
        if L == 0:
            return
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = -uy, ux
        ext = t / 2 if w.get("extend", True) else 0
        low = w.get("h", 99) < 1.5  # parapet / low wall drawn lighter
        color = "#777" if low else "#1d1d1d"

        def P(s, o):
            return (a[0] + ux * s + nx * o, a[1] + uy * s + ny * o)

        cuts, start = [], -ext
        for o in ops:
            cuts.append((start, o["at"]))
            start = o["at"] + o["width"]
        cuts.append((start, L + ext))
        for s0, s1 in cuts:
            if s1 - s0 > 1e-6:
                self.poly([P(s0, -t / 2), P(s1, -t / 2), P(s1, t / 2), P(s0, t / 2)], color)
        for o in ops:
            s0, s1 = o["at"], o["at"] + o["width"]
            kind = o["kind"]
            if kind == "window":
                for off in (-t / 2, 0, t / 2):
                    self.line(P(s0, off), P(s1, off), "#1d1d1d", 1)
                self.line(P(s0, -t / 2), P(s0, t / 2), "#1d1d1d", 1)
                self.line(P(s1, -t / 2), P(s1, t / 2), "#1d1d1d", 1)
            elif kind == "glass_door":
                self.line(P(s0, 0.02), P((s0 + s1) / 2 + 0.05, 0.02), "#1d1d1d", 1.5)
                self.line(P((s0 + s1) / 2 - 0.05, -0.02), P(s1, -0.02), "#1d1d1d", 1.5)
            elif kind == "sliding_door":
                # Leaf drawn parked beside the opening on the `flip` side; dashed line marks its track.
                side = -1 if o.get("flip") else 1
                width = s1 - s0
                off = side * (t / 2 + 0.04)
                p0, p1 = (s0 - width, s0) if o.get("slide", "left") == "left" else (s1, s1 + width)
                self.line(P(p0, off), P(p1, off), "#1d1d1d", 3)
                self.line(P(s0, off), P(s1, off), "#777", 1, 'stroke-dasharray="4,3"')
            elif kind == "garage":
                self.line(P(s0, 0), P(s1, 0), "#1d1d1d", 1, 'stroke-dasharray="8,4"')
            elif kind == "door":
                hinge_at_end = o.get("swing", "left") == "right"
                side = -1 if o.get("flip") else 1
                width = s1 - s0
                hinge = s1 if hinge_at_end else s0
                tip_s = hinge
                hp = P(hinge, side * t / 2)
                leaf_end = P(tip_s, side * (t / 2 + width))
                free = P(s0 if hinge_at_end else s1, side * t / 2)
                self.line(hp, leaf_end, "#1d1d1d", 2)
                r = width * PX
                sweep = self.arc_sweep(hp, leaf_end, free)
                self.add(f'<path d="M {self.X(leaf_end[0]):.1f} {self.Y(leaf_end[1]):.1f} A {r:.1f} {r:.1f} 0 0 {sweep} '
                         f'{self.X(free[0]):.1f} {self.Y(free[1]):.1f}" fill="none" stroke="#777" stroke-width="1"/>')

    def draw_tags(self):
        """Opening tags (C1, S1…) just outside outer walls, on the +normal side of inner walls."""
        walls = {w["id"]: w for w in self.fl.get("walls", [])}
        for o, tag, _ in self.ops:
            w = walls[o["wall"]]
            a, b = w["a"], w["b"]
            Lw = math.dist(a, b)
            ux, uy = (b[0] - a[0]) / Lw, (b[1] - a[1]) / Lw
            m = o["at"] + o["width"] / 2
            cx, cy = a[0] + ux * m, a[1] + uy * m
            off = self.wall_t(w) / 2 + 0.3
            best, best_area = None, -1
            for sgn in (1, -1):
                px, py = cx - uy * off * sgn, cy + ux * off * sgn
                if not (0 <= px <= self.W and 0 <= py <= self.D):  # outer wall: tag goes outside
                    best = (px, py)
                    break
                r = room_at(self.fl, px, py)
                area = r["rect"][2] * r["rect"][3] if r else 0
                if area > best_area:  # inner wall: tag on the larger room's side, clear of small-room labels
                    best, best_area = (px, py), area
            X, Y = self.X(best[0]), self.Y(best[1])
            self.add(f'<rect x="{X - 15:.1f}" y="{Y - 10:.1f}" width="30" height="17" rx="3" fill="#fff" '
                     f'stroke="#c0392b" stroke-width="1"/>')
            self.text(X, Y + 3, tag, size=10, weight="bold", color="#c0392b", raw=True)

    def draw_tables(self):
        x0, y = self.tx0, 110
        widths_op = [42, 78, 100, 56, 50, 300]
        widths_pr = [190, 34, 150, 74, 148]

        def table(title, cols, rows, widths, y):
            self.text(x0, y, title, size=15, weight="bold", anchor="start", raw=True)
            y += 22
            xs = [x0]
            for wd in widths:
                xs.append(xs[-1] + wd)
            self.add(f'<rect x="{x0}" y="{y - 15}" width="{xs[-1] - x0}" height="22" fill="#f1f1f1"/>')
            for i, c in enumerate(cols):
                self.text(xs[i] + 6, y, c, size=11, weight="bold", anchor="start", raw=True)
            for r in rows:
                y += 24
                self.add(f'<line x1="{x0}" y1="{y - 16}" x2="{xs[-1]}" y2="{y - 16}" stroke="#ddd"/>')
                for i, c in enumerate(r):
                    color = "#c0392b" if (i == 0 and cols is self.L["op_cols"]) else "#333"
                    self.text(xs[i] + 6, y, c, size=11, anchor="start", color=color,
                              weight="bold" if color != "#333" else "normal", raw=True)
            return y + 40

        y = table(self.L["op_title"], self.L["op_cols"], [c for _, _, c in self.ops], widths_op, y)
        if self.props:
            y = table(self.L["pr_title"], self.L["pr_cols"], self.props, widths_pr, y)
            self.text(x0, y - 18, self.L["dashed"], size=10, anchor="start", color="#888", raw=True)

    def draw_room_dims(self, r):
        """Length of each wall of the room, written just inside that wall."""
        x, y, w, d = r["rect"]
        color = "#1f6f8b"

        def fmt(v):
            return f"{v:.2f}".rstrip("0").rstrip(".") + " m"

        if d < 2.4:  # narrow room (passage, corridor): one width label, kept clear of the room name
            self.text(x + min(w * 0.18, 1.6), y + 0.28, fmt(w), size=11, color=color)
        else:
            self.text(x + w / 2, y + 0.28, fmt(w), size=11, color=color)      # front edge
            self.text(x + w / 2, y + d - 0.36, fmt(w), size=11, color=color)  # back edge
        for xx in (x + 0.36, x + w - 0.24):                                    # side edges
            X, Y = self.X(xx), self.Y(y + d / 2)
            self.add(f'<text x="{X:.1f}" y="{Y:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="11" '
                     f'text-anchor="middle" fill="{color}" transform="rotate(-90 {X:.1f} {Y:.1f})">{fmt(d)}</text>')

    def arc_sweep(self, c, p0, p1):
        v0 = (self.X(p0[0]) - self.X(c[0]), self.Y(p0[1]) - self.Y(c[1]))
        v1 = (self.X(p1[0]) - self.X(c[0]), self.Y(p1[1]) - self.Y(c[1]))
        return 1 if v0[0] * v1[1] - v0[1] * v1[0] > 0 else 0

    def draw_stair(self, s):
        x, y, w, d = s["rect"]
        self.poly([(x, y), (x + w, y), (x + w, y + d), (x, y + d)], "#ffffff", "#444", 1)
        rise = s.get("rise", self.fl.get("height", self.defaults["floor_height"]))
        n = s.get("steps", max(2, round(rise / 0.17)))
        dirn = s.get("dir", "+y")
        along_y = dirn in ("+y", "-y")
        for i in range(1, n):
            if along_y:
                yy = y + d * i / n
                self.line((x, yy), (x + w, yy), "#666", 0.8)
            else:
                xx = x + w * i / n
                self.line((xx, y), (xx, y + d), "#666", 0.8)
        cx, cy = x + w / 2, y + d / 2
        a, b = {"+y": ((cx, y + 0.2), (cx, y + d - 0.2)), "-y": ((cx, y + d - 0.2), (cx, y + 0.2)),
                "+x": ((x + 0.2, cy), (x + w - 0.2, cy)), "-x": ((x + w - 0.2, cy), (x + 0.2, cy))}[dirn]
        self.line(a, b, "#c0392b", 1.5)
        self.add(f'<circle cx="{self.X(b[0]):.1f}" cy="{self.Y(b[1]):.1f}" r="4" fill="#c0392b"/>')
        self.text(a[0], a[1] - 0.25 if dirn != "-y" else a[1] + 0.15, self.L["up"], size=10, color="#c0392b")

    def draw_dimensions(self):
        y0 = self.by0 - 0.9
        self.line((0, y0), (self.W, y0), "#444", 1)
        for x in (0, self.W):
            self.line((x, y0 - 0.15), (x, y0 + 0.15), "#444", 1)
        self.text(self.W / 2, y0 - 0.35, f"{self.W:g} m", size=13)
        x0 = self.bx0 - 0.9
        self.line((x0, 0), (x0, self.D), "#444", 1)
        for y in (0, self.D):
            self.line((x0 - 0.15, y), (x0 + 0.15, y), "#444", 1)
        X, Y = self.X(x0) - 10, self.Y(self.D / 2)
        self.add(f'<text x="{X:.1f}" y="{Y:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="13" '
                 f'text-anchor="middle" transform="rotate(-90 {X:.1f} {Y:.1f})">{self.D:g} m</text>')
        # street label
        self.text(self.W / 2, self.by0 - 1.6, self.L["street"], size=11, color="#888")

    def draw_north(self):
        facing = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SW": 225, "W": 270, "NW": 315}[
            self.spec["lot"].get("front", "S")]
        theta = math.radians(0 - (facing + 180))
        cx, cy = self.draw_w - 120, 120
        dx, dy = math.sin(theta) * 40, -math.cos(theta) * 40
        self.add(f'<circle cx="{cx}" cy="{cy}" r="48" fill="none" stroke="#bbb"/>')
        self.add(f'<line x1="{cx - dx:.1f}" y1="{cy - dy:.1f}" x2="{cx + dx:.1f}" y2="{cy + dy:.1f}" '
                 f'stroke="#c0392b" stroke-width="3"/>')
        self.add(f'<circle cx="{cx + dx:.1f}" cy="{cy + dy:.1f}" r="5" fill="#c0392b"/>')
        self.text(cx + dx * 1.45, cy + dy * 1.45 + 5, self.L["north"], size=16, weight="bold", color="#c0392b", raw=True)

    def draw_scale(self):
        x0, y = self.draw_w - 5 * PX - 40, self.height_px - 50
        for i in range(5):
            fill = "#222" if i % 2 == 0 else "#fff"
            self.add(f'<rect x="{x0 + i * PX}" y="{y}" width="{PX}" height="8" fill="{fill}" stroke="#222"/>')
        self.text(x0, y - 8, "0", size=11, raw=True)
        self.text(x0 + 5 * PX, y - 8, "5 m", size=11, raw=True)


# ---------------------------------------------------------------- validation

def overlap(r1, r2):
    x1, y1, w1, d1 = r1
    x2, y2, w2, d2 = r2
    ox = min(x1 + w1, x2 + w2) - max(x1, x2)
    oy = min(y1 + d1, y2 + d2) - max(y1, y2)
    return ox * oy if ox > 0 and oy > 0 else 0.0


def validate(spec):
    errors, warnings = [], []
    W, D = spec["lot"]["width"], spec["lot"]["depth"]
    d_fh = spec.get("defaults", {}).get("floor_height", 3.4)
    ids = set()
    for fl in spec["floors"]:
        fid = fl["id"]
        if fid in ids:
            errors.append(f"duplicate floor id {fid}")
        ids.add(fid)
        fh = fl.get("height", d_fh)
        walls = {w["id"]: w for w in fl.get("walls", [])}
        for o in fl.get("openings", []):
            w = walls.get(o["wall"])
            if not w:
                errors.append(f"{fid}: opening refers to missing wall '{o['wall']}'")
                continue
            L = math.dist(w["a"], w["b"])
            if o["at"] < 0 or o["at"] + o["width"] > L + 1e-6:
                errors.append(f"{fid}/{w['id']}: opening at {o['at']}+{o['width']} exceeds wall length {L:.2f}")
            sill = o.get("sill", 0.9 if o["kind"] == "window" else 0)
            h = o.get("height", 1.4 if o["kind"] == "window" else 2.2)
            if sill + h > w.get("h", fh) + 1e-6:
                errors.append(f"{fid}/{w['id']}: opening top {sill + h:.2f} m above wall height")
            if o["kind"] in ("door", "sliding_door") and o["width"] < 0.7:
                warnings.append(f"{fid}/{w['id']}: door {o['width']} m is narrow (< 0.7 m)")
        rooms = fl.get("rooms", [])
        for r in rooms:
            x, y, w, d = r["rect"]
            if x < -0.15 or y < -0.15 or x + w > W + 0.15 or y + d > D + 0.15:
                errors.append(f"{fid}/{r['id']}: room is outside the lot")
            if r.get("kind") != "void" and not r.get("outdoor") and min(w, d) < 1.2:
                warnings.append(f"{fid}/{r['id']}: room is only {min(w, d):g} m wide")
        for i in range(len(rooms)):
            for j in range(i + 1, len(rooms)):
                a = overlap(rooms[i]["rect"], rooms[j]["rect"])
                nested = rooms[i].get("within") == rooms[j]["id"] or rooms[j].get("within") == rooms[i]["id"]
                if a > 0.05 and not nested:
                    warnings.append(f"{fid}: rooms {rooms[i]['id']} and {rooms[j]['id']} overlap by {a:.2f} m²")
        for s in fl.get("stairs", []):
            rise = s.get("rise", fh)
            n = s.get("steps", max(2, round(rise / 0.17)))
            x, y, w, d = s["rect"]
            run = d if s.get("dir", "+y") in ("+y", "-y") else w
            riser, tread = rise / n, run / n
            if not 0.14 <= riser <= 0.19:
                warnings.append(f"{fid}: stair riser {riser * 100:.1f} cm (comfortable 15–18 cm)")
            if tread < 0.24:
                warnings.append(f"{fid}: stair tread {tread * 100:.1f} cm (needs >= 25 cm)")
            if (w if s.get("dir", "+y") in ("+y", "-y") else d) < 0.8:
                warnings.append(f"{fid}: stair is narrower than 0.8 m")
    for c in spec.get("cameras", []):
        for key in ("id", "from", "to"):
            if key not in c:
                errors.append(f"camera missing '{key}': {c}")
    return errors, warnings


def to_png(svg, png):
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-z", "1.5", "-b", "white", "-o", png, svg], check=True)
    elif shutil.which("magick"):
        subprocess.run(["magick", "-density", "144", svg, png], check=True)
    else:
        print("[warn] no SVG converter (install librsvg); PNG skipped")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()
    with open(args.spec) as f:
        spec = json.load(f)
    lang = spec.get("language", "en")
    L = LABELS.get(lang, LABELS["en"])
    errors, warnings = validate(spec)

    report = [f"# {spec.get('project', 'House')} — {L['report']}", ""]
    grand = 0.0
    for fl in spec["floors"]:
        report += [f"## {fl.get('name', fl['id'])}", "", f"| {L['room']} | {L['size']} | {L['area']} |", "|---|---|---|"]
        total = 0.0
        for r in fl.get("rooms", []):
            if r.get("kind") == "void":
                continue
            x, y, w, d = r["rect"]
            # Rows show gross w × d; a nested room is already inside its parent, so it is not added again.
            area = w * d
            nested = [c for c in fl.get("rooms", []) if c.get("within") == r["id"]]
            parent = next((q.get("name", q["id"]) for q in fl.get("rooms", []) if q["id"] == r.get("within")), r.get("within"))
            name = r.get("name", r["id"]) + (f" ({L['in']} {parent})" if parent else "")
            if parent:
                note = " (" + L["counted"].format(p=parent) + ")"
            else:
                total += area
                note = " (" + L["incl"] + " " + ", ".join(f"{c.get('name', c['id'])} {c['rect'][2] * c['rect'][3]:.1f} m²" for c in nested) + ")" if nested else ""
            report.append(f"| {name} | {w:g} × {d:g} m | {area:.1f} m²{note} |")
        grand += total
        report += [f"| **{L['total']}** | | **{total:.1f} m²** |", ""]
    report += [f"**{L['total']}: {grand:.1f} m²**", ""]
    for fl in spec["floors"]:
        ops = opening_schedule(fl, L)
        if ops:
            report += [f"## {L['op_title']} — {fl.get('name', fl['id'])}", ""] + md_table(L["op_cols"], [c for _, _, c in ops]) + [""]
        prs = prop_schedule(fl, L)
        if prs:
            report += [f"## {L['pr_title']} — {fl.get('name', fl['id'])}", ""] + md_table(L["pr_cols"], prs) + [""]
    report += [f"## {L['checks']}", ""]
    report += [f"- ❌ {e}" for e in errors] + [f"- ⚠️ {w}" for w in warnings]
    if not errors and not warnings:
        report.append(f"- ✅ {L['ok']}")

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "areas.md"), "w") as f:
        f.write("\n".join(report) + "\n")
    if not args.check_only:
        for fl in spec["floors"]:
            svg = Plan(spec, fl, lang).draw()
            base = os.path.join(args.out, f"plan-{fl['id']}")
            with open(base + ".svg", "w") as f:
                f.write(svg)
            to_png(base + ".svg", base + ".png")
            print(f"[plan] {base}.png")
    print("\n".join(report[-(len(errors) + len(warnings) or 1):]))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
