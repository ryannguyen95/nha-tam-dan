#!/usr/bin/env python3
"""Build the Vietnamese showcase page of a design version: ONE scrolling page in the Claude Design
"kiểu A" theme (templates/showcase.html — do not restyle): Hành trình (walkthrough with A/B/compare slider and
camera dot on the plan), Mặt bằng, Khối 3D, Hồ sơ kỹ thuật, Dự toán. Output: <V>/10-showcase/index.html + img/*.jpg (publish this folder
as the artifact; republish to the SAME artifact slug after every design change).

usage: build_showcase.py --version output/version6 [--title "Nhà Tam Dân"]
Reads: house.json, 03-floorplan/areas.md + plan-F1.png, 04-massing/*.png, 06-views/*.png + viewlist.md,
       08-final/NN-<id>.png, 09-estimate/boq-data.js, ../STATUS.md.  Needs ImageMagick (`magick`).
"""
import argparse, json, re, subprocess, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

MAT_VN = {
    "roof_tile": "Ngói phẳng xanh than", "gravel": "Sỏi sân", "paint_ivory": "Sơn tường trắng ngà",
    "stone_split": "Đá chẻ tối chân tường", "marble_white": "Marble trắng", "tile_marble_cream": "Gạch marble kem 120 × 60",
    "wood_walnut": "Gỗ óc chó", "wood_oak": "Sàn gỗ sồi", "tile_wc": "Gạch WC xám", "stone_outdoor": "Đá lát ngoài trời",
    "leather_champagne": "Bọc ghế màu champagne", "fabric_cream": "Vải bọc kem", "tv_black": "Màn hình TV",
    "cabinet_white": "Tủ bếp trắng", "brass": "Đồng thau", "ceramic": "Sứ vệ sinh trắng", "plant": "Cây xanh",
}
FLOOR_VN = {"tile_marble_cream": "Gạch marble kem", "wood_oak": "Sàn gỗ sồi", "tile_wc": "Gạch WC", "stone_outdoor": "Đá lát ngoài trời"}
DESIGN_IN = [
    "Sàn phòng khách, bếp, lối đi: gạch giả marble xám nhạt khổ lớn 120 × 60 cm, vân trắng mờ, bề mặt satin. Phòng ngủ: sàn gỗ sồi tấm dài.",
    "Tường sơn trắng ngà. Mảng tường điểm (tường TV) ốp tấm sứ khổ lớn bóng màu ngà, vân xám mảnh.",
    "Điểm nhấn: lam gỗ óc chó dựng đứng hai bên tường TV và sau đầu giường.",
    "Trần phẳng màu trắng, có hộp đèn hắt LED 3000 K quanh trần và vài đèn âm trần đen mỏng. Không dùng đèn chùm.",
    "Mọi cửa sổ và cửa kính có rèm hai lớp: vải lanh xám than và voan trắng, kéo gọn hai bên.",
    "Khung cửa nhôm đen mờ, mảnh.",
    "Bọc nệm màu kem, be; gối màu nâu cognac và một gối họa tiết răng cưa đen trắng.",
    "Đồ gỗ rời bằng óc chó, cạnh bo mềm. Mặt đá màu xám vân marble.",
    "Phụ kiện kim loại đen mờ và một ít đồng thau (đèn tường, tay nắm, chân đèn).",
    "Không khí chung: sang trọng hiện đại, ánh sáng ấm hòa ánh sáng ban ngày.",
]
DESIGN_OUT = [
    "Mái 4 mái ghép chữ L, ngói phẳng màu xanh than, diềm mái trắng.",
    "Tường ngoài trắng ngà, chân tường ốp đá chẻ tối màu dọc mặt tiền, khung cửa đen.",
    "Cửa chính 3 tấm kính rộng 3,0 m nằm giữa tường phòng khách; hai cửa sổ 4 ô bậu cao 0,5 m ở mặt tiền.",
    "Tam cấp hai bậc đá marble dẫn vào cửa chính. Sân lát đá xám nhạt, thảm cỏ và cây thấp dọc chân tường.",
    "Hành lang vườn phía sau lộ thiên, lát đá, có chậu cây, đón nắng trời vào hai phòng ngủ qua vách kính.",
    "Tường dày 200 mm (tường ngoài), 100 mm (tường ngăn); sàn nâng cốt +0,45 m; chiều cao tầng 3,2 m.",
]
IDEA = ("Một ngôi nhà một tầng thấp và tĩnh, tinh thần hiện đại ấm áp: phòng khách và bếp mở ngay lối vào, lối đi nội bộ yên tĩnh "
        "dẫn tới hai phòng ngủ có WC riêng, và một hành lang vườn lộ thiên phía sau để mọi phòng ngủ đều nhìn ra cây xanh và đón nắng. "
        "Mái 4 mái ngói tối với mái hiên sâu che nắng cho các mảng kính lớn.")


def sh(*a):
    subprocess.run(a, check=True)


def md_tables(text):
    """return list of tables; each table = list of rows (list of cells), header excluded"""
    tabs, cur = [], None
    for ln in text.splitlines():
        if ln.startswith("|"):
            cells = [c.strip().replace("**", "") for c in ln.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            if cur is None:
                cur = []
                tabs.append(cur)
            cur.append(cells)
        else:
            cur = None
    return tabs


def dec(x):
    """Vietnamese decimal comma in display strings (1.8 -> 1,8); recurses into lists and dicts."""
    if isinstance(x, str):
        return re.sub(r"(?<=\d)\.(?=\d)", ",", x)
    if isinstance(x, list):
        return [dec(i) for i in x]
    if isinstance(x, dict):
        return {k: dec(v) for k, v in x.items()}
    return x


def vn(n, d=1):
    s = f"{n:.{d}f}".rstrip("0").rstrip(".") if d else str(n)
    return s.replace(".", ",")


def make_icons(d):
    """Home-screen icons: ivory house glyph on ink. maskable keeps the glyph inside the safe zone."""
    def draw(size, scale, name):
        c = size / 2
        k = size * scale / 100
        def P(x, y): return f"{c + (x - 50) * k:.1f},{c + (y - 50) * k:.1f}"
        roof = " ".join(P(x, y) for x, y in [(50, 22), (82, 48), (76, 48), (50, 27), (24, 48), (18, 48)])
        body = " ".join(P(x, y) for x, y in [(27, 52), (50, 33), (73, 52), (73, 78), (27, 78)])
        door = " ".join(P(x, y) for x, y in [(44, 78), (44, 60), (56, 60), (56, 78)])
        sh("magick", "-size", f"{size}x{size}", "xc:#1D1A16", "-fill", "#F4EFE6", "-draw", f"polygon {body}",
           "-fill", "#C42B18", "-draw", f"polygon {door}", "-fill", "#F4EFE6", "-draw", f"polygon {roof}",
           str(d / name))
    draw(192, 1.0, "icon-192.png")
    draw(512, 1.0, "icon-512.png")
    draw(512, 0.78, "icon-maskable-512.png")
    draw(180, 0.92, "apple-touch-icon.png")


def make_og(hero_jpg, out, title, sub):
    """1200x630 link-preview card: facade photo, dark gradient, serif title (Georgia ships with macOS)."""
    font = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
    reg = "/System/Library/Fonts/Supplemental/Georgia.ttf"
    sh("magick", str(hero_jpg), "-resize", "1200x630^", "-gravity", "center", "-extent", "1200x630",
       "(", "-size", "1200x630", "gradient:#00000000-#000000d8", ")", "-compose", "over", "-composite",
       "-gravity", "southwest", "-fill", "#C42B18", "-draw", "rectangle 60,520 140,525",
       "-font", font, "-pointsize", "84", "-fill", "#F4EFE6", "-annotate", "+60+100", title,
       "-font", reg, "-pointsize", "30", "-fill", "#E6DDCD", "-annotate", "+60+50", sub,
       "-strip", "-quality", "86", str(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--title", default="Nhà Tam Dân")
    ap.add_argument("--site", default="https://ryannguyen95.github.io/nha-tam-dan/", help="public base URL (for link previews)")
    a = ap.parse_args()
    V = Path(a.version)
    out = V / "10-showcase"
    img = out / "img"
    img.mkdir(parents=True, exist_ok=True)
    spec = json.load(open(V / "house.json"))
    areas = md_tables((V / "03-floorplan/areas.md").read_text())
    viewlist = md_tables((V / "06-views/viewlist.md").read_text())[0][1:]
    status = (V.parent / "STATUS.md").read_text()

    def jpg(src, dst, w, q=84):
        sh("magick", str(src), "-resize", f"{w}x>", "-strip", "-interlace", "Plane", "-quality", str(q), str(img / dst))
        return "img/" + dst

    # floor plan: crop the drawing only (tables are rendered in HTML)
    plan = V / "03-floorplan/plan-F1.png"
    # re-render labels in the site font (Be Vietnam Pro); same pixel size, so crop/dot math is unchanged
    svg_src, plan_font = V / "03-floorplan/plan-F1.svg", img / "_plan-font.png"
    if svg_src.exists():
        r = subprocess.run(["node", str(Path(__file__).parent / "plan_fonts.js"), str(svg_src), str(plan_font)],
                           capture_output=True, text=True)
        if r.returncode == 0 and plan_font.exists():
            plan = plan_font
        else:
            print("warn: plan font render failed, using original PNG:", (r.stdout + r.stderr).strip()[:200])
    sh("magick", str(plan), "-crop", "1830x1617+0+0", "+repage", "-trim", "-bordercolor", "white", "-border", "30",
       "-resize", "2000x>", "-strip", "-quality", "90", str(img / "mat-bang.jpg"))

    # camera dots: model (x, y) -> pixel in mat-bang.jpg, as % of the image
    import plan2d
    pl = plan2d.Plan(spec, spec["floors"][0], "vi")
    box = subprocess.run(["magick", str(plan), "-crop", "1830x1617+0+0", "+repage", "-format", "%@", "info:"],
                         capture_output=True, text=True, check=True).stdout.strip()  # trim box WxH+X+Y
    plan_font.unlink(missing_ok=True)
    m = re.match(r"(\d+)x(\d+)\+(\d+)\+(\d+)", box)
    tw, th, tx, ty = map(int, m.groups())
    iw, ih = tw + 60, th + 60
    k = min(1.0, 2000 / iw)
    cams = {c["id"]: c for c in spec["cameras"]}

    def dot(cid):
        c = cams.get(cid)
        if not c:
            return 50, 50
        fx, fy = c["from"][0], c["from"][1]
        px, py = pl.X(fx) - tx + 30, pl.Y(fy) - ty + 30
        return round(min(max(px / iw * 100, 2), 98), 1), round(min(max(py / ih * 100, 2), 98), 1)

    massing = []
    for f, t, d in [("_front.png", "Mặt tiền", "Nhìn thẳng vào mặt tiền: mái, cửa chính 3 tấm kính, hai cửa sổ."),
                    ("v00-exterior.png", "Góc 3/4", "Hình khối nhìn chéo từ ngoài sân."),
                    ("_aerial.png", "Toàn cảnh trên cao", "Mái chữ L, hành lang lộ thiên và vị trí so với sân trống."),
                    ("cutaway-F1.png", "Cắt mái, nhìn mặt bằng", "Bóc mái để thấy bố trí phòng trong khối nhà."),
                    ("wc-tu.png", "WC và tủ âm tường", "Cắt ngang tường để thấy thiết bị WC và tủ cửa kéo kề bên.")]:
        if (V / "04-massing" / f).exists():
            massing.append([jpg(V / "04-massing" / f, "khoi-" + Path(f).stem.strip("_") + ".jpg", 1600), t, d])

    names = {r[1]: (r[2], r[3]) for r in viewlist}
    views = []
    for r in viewlist:
        p = V / "06-views" / f"{r[1]}.png"
        if p.exists():
            views.append({"id": r[1], "name": r[2], "note": r[3], "img": jpg(p, f"goc-{r[1]}.jpg", 1280, 82)})
    vimg = {v["id"]: v["img"] for v in views}
    finals = []
    for p in sorted((V / "08-final").glob("[0-9][0-9]-*.png")):
        vid = p.stem[3:]
        nm, note = names.get(vid, (vid, ""))
        dx, dy = dot(vid)
        finals.append({"id": vid, "name": nm, "note": note, "img": jpg(p, f"cuoi-{vid}.jpg", 1700, 86),
                       "blender": vimg.get(vid), "x": dx, "y": dy})

    # rooms
    fl = spec["floors"][0]
    floor_of = {r["name"]: FLOOR_VN.get(r.get("floor_material"), "") for r in fl["rooms"]}
    rooms = []
    total = ""
    for r in areas[0][1:]:
        if r[0] == "Tổng":
            total = r[2]
            continue
        rooms.append({"name": r[0], "size": r[1], "area": r[2], "floor": floor_of.get(r[0], "")})
    doors = areas[1][1:] if len(areas) > 1 else []
    props = areas[2][1:] if len(areas) > 2 else []
    props = [[p[0], p[1], p[2], p[3], p[4]] for p in props]

    lot = spec["lot"]
    dflt = spec["defaults"]
    roof = spec["roof"]
    mats = [[MAT_VN.get(k, k), v["color"]] for k, v in spec["materials"].items() if k in MAT_VN]
    beds = sum(1 for r in fl["rooms"] if r["id"].startswith("bed"))
    wcs = sum(1 for r in fl["rooms"] if r["id"].startswith("wc"))
    stats = [
        ["Diện tích xây dựng", f"{total or ''}", f"{vn(lot['width'])} × {vn(lot['depth'])} m"],
        ["Số tầng", "1 tầng", f"Cao tầng {vn(dflt['floor_height'])} m"],
        ["Cốt nền", "+0,45 m", "So với mặt sân"],
        ["Phòng", f"{beds} ngủ · {wcs} WC", "Khách và bếp liền nhau"],
        ["Tường", f"{int(dflt['wall_thickness']*1000)} / {int(dflt['interior_wall_thickness']*1000)} mm", "Tường ngoài / tường ngăn"],
        ["Mái", f"4 mái, dốc {roof.get('pitch_deg', 25)}°", "Hai mái ghép chữ L, ngói phẳng"],
        ["Cửa", f"{len(doors)} ô cửa", "Khung nhôm đen, kính cường lực"],
        ["Hướng", "Cửa chính hướng Nam", "Giả định, chưa xác nhận"],
    ]
    ver_rows = md_tables(status)[0][1:]
    cur = re.search(r"Version hiện tại:\s*\**\s*(version\d+)", status)
    version = cur.group(1) if cur else V.name
    hero = finals[0]["img"] if finals else (views[0]["img"] if views else "")
    boq = (V / "09-estimate/boq-data.js").read_text()
    data = {
        "project": a.title, "version": version, "hero": hero,
        "tagline": f"Nhà một tầng {vn(lot['width'])} × {vn(lot['depth'])} m: phòng khách và bếp mở, hai phòng ngủ có WC riêng, hành lang vườn đón nắng.",
        "chips": [f"{total}", "1 tầng", f"{beds} phòng ngủ · {wcs} WC", "Mái ngói xanh than", version],
        "stats": stats, "idea": IDEA, "rooms": rooms, "totalArea": total, "doors": doors, "props": props, "materials": mats,
        "designIn": DESIGN_IN, "designOut": DESIGN_OUT, "versions": ver_rows,
        "plan": "img/mat-bang.jpg", "lotText": f"{vn(lot['width'])} × {vn(lot['depth'])} m", "massing": massing,
        "views": views, "finals": finals,
        "heroStats": [[total, "Diện tích xây dựng"], ["1 tầng", f"Cao {vn(dflt['floor_height'])} m, cốt nền +0,45"],
                      [f"{beds} ngủ · {wcs} WC", "Mỗi phòng một WC riêng"], [f"{len(finals)} góc nhìn", "Nội thất và ngoại thất"]],
        "areaNum": float(re.sub(r"[^\d.]", "", total.replace(",", ".")) or 100), "planRatio": f"{iw} / {ih}",
    }
    for k in ("tagline", "chips", "stats", "rooms", "totalArea", "doors", "props", "versions", "heroStats"):
        data[k] = dec(data[k])
    T = Path(__file__).parent.parent / "templates"
    blob = json.dumps(data, ensure_ascii=False)

    totalv = total.replace(".", ",")
    desc = f"Hồ sơ thiết kế nhà một tầng {totalv}: mặt bằng, khối 3D, {len(finals)} góc nhìn nội thất và ngoại thất, dự toán xây dựng."
    make_og(img / "cuoi-s01-facade.jpg" if (img / "cuoi-s01-facade.jpg").exists() else img / Path(hero).name,
            img / "og-cover.jpg", a.title, f"Hồ sơ thiết kế · {totalv} · {beds} phòng ngủ · {len(finals)} góc nhìn")

    def fill(t):
        site = a.site if a.site.endswith("/") else a.site + "/"
        return t.replace("__DESC__", desc).replace("__SITE__", site).replace("__TITLE__", a.title).replace("/*BOQ_DATA*/", boq).replace("__DATA__", blob)

    # One link, two pages: index.html = loader, desktop.html, m.html (mobile-only design), + PWA files.
    (out / "desktop.html").write_text(fill((T / "showcase.html").read_text()))
    mob = T / "mobile.html"
    (out / "m.html").write_text(fill(mob.read_text()) if mob.exists() else fill((T / "showcase.html").read_text()))
    (out / "index.html").write_text(fill((T / "index-switch.html").read_text()))
    (out / "manifest.webmanifest").write_text(fill((T / "manifest.webmanifest").read_text()))
    icons = out / "icons"
    icons.mkdir(exist_ok=True)
    make_icons(icons)
    import hashlib, time
    files = ["./", "index.html", "desktop.html", "m.html", "manifest.webmanifest"] + \
            sorted("icons/" + f.name for f in icons.glob("*.png")) + sorted("img/" + f.name for f in img.glob("*.jpg"))
    ver = hashlib.md5((str(time.time()) + blob).encode()).hexdigest()[:10]
    (out / "sw.js").write_text((T / "sw.js").read_text().replace("__SWVER__", "nhatamdan-" + ver).replace(
        "__PRECACHE__", json.dumps(files)))
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file()) / 1e6
    print(f"ok: {out}/index.html, {len(list(img.glob('*.jpg')))} images, {size:.1f} MB; views={len(views)} finals={len(finals)} massing={len(massing)}")


if __name__ == "__main__":
    main()
