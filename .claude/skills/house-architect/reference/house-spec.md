# house.json — schema

`output/version<N>/house.json` (current version) is the single source of truth. Plans, the 3D model, renders and
views are all generated from it; never edit a generated file by hand.
Working example: `templates/house.example.json` (5 × 18 m townhouse, 2 floors, light well).

## Coordinates

- Meters. `x` runs across the lot (left → right as seen from the street), `y` runs into
  the lot (`y = 0` is the street facade), `z` is up.
- Rectangles are `[x, y, width, depth]`.
- Walls are **centerlines** from `a` to `b`. A 0.2 m exterior wall on `x = 0` occupies
  `-0.1 … 0.1`. Walls are extended by half their thickness at both ends so corners close.

## Top level

| Key | Meaning |
|---|---|
| `project` | Title on plans |
| `language` | `"en"` or `"vi"`, labels on plans and areas.md |
| `lot` | `{width, depth, front}`; `front` = compass direction the street facade faces: `N NE E SE S SW W NW` |
| `defaults` | `wall_thickness` (0.2), `interior_wall_thickness` (0.1), `floor_height` (3.4), `slab` (0.15) |
| `floors[]` | Bottom to top, see below |
| `roof` | `{kind: "flat", parapet, voids[], material}` or `{kind: "gable", pitch_deg, ridge: "x"\|"y", overhang, material}` or `{kind: "hip", pitch_deg, overhang, footprint, material}`. `footprint` [x,y,w,d] limits the roof (leave an open-air court uncovered); hip `overhang` may be `{front,back,left,right}`. `parts: [{footprint, overhang, …}, …]` builds several roofs (each takes the shared keys plus its own) that overlap where they meet, e.g. an L of two hips: extend one part's overhang into the other so the slopes intersect into a valley |
| `site` | `{street: true, ground_material, neighbors: {height, left, right, gap}}`. Townhouses: add neighbors, they shape light and the facade shot |
| `materials` | Overrides / additions to the library: `{"name": {"color": "#hex", "roughness": 0.5, "metallic": 0}}` |
| `plan` | `{room_dimensions: false}`. `true` writes each wall length along the walls (the client found it too busy, so it is off by default) |
| `render` | `{resolution: [w, h], samples, sun: {azimuth, elevation}, sun_strength, sky_strength, exposure}` |
| `cameras[]` | Shots, see below |

## Floor

```json
{ "id": "F1", "name": "Ground floor", "elevation": 0.0, "height": 3.6,
  "rooms":    [{ "id": "living", "name": "Living room", "rect": [0,5,5,6], "floor_material": "wood_floor" }],
  "walls":    [{ "id": "front", "a": [0,0], "b": [5,0], "kind": "exterior", "material": "paint_white" }],
  "openings": [{ "wall": "front", "kind": "glass_door", "at": 0.6, "width": 3.8, "height": 2.6 }],
  "stairs":   [{ "rect": [3.9,9.6,1.0,5.0], "dir": "-y", "steps": 20, "material": "wood" }],
  "voids":    [{ "rect": [3.9,9.6,1.0,5.0] }],
  "props":    [{ "name": "sofa", "rect": [0.3,7,0.9,2.4], "h": 0.8, "material": "fabric" }] }
```

- `elevation` defaults to the previous floor's elevation + height.
- **rooms**: `outdoor: true` (yard, balcony, light well floor: no auto light), `kind: "void"`
  (double height / light well: no floor finish, label only), `light_watts` to override the auto
  ceiling light in final renders.
- **walls**: `kind: "interior"` uses the thin default; `t` sets thickness; `h` sets height
  (parapets / balcony walls ~1.1 m); `extend: false` to stop corner extension.
- **openings**: `kind` = `door` | `sliding_door` | `glass_door` | `window` | `opening` (empty hole) | `garage`.
  `at` = distance from wall start `a` to the opening's near edge. Defaults: doors sill 0 /
  height 2.2, windows sill 0.9 / height 1.4. Doors: `swing: "left"|"right"` (hinge at the
  start / end), `flip: true` (swing to the other side), `panel: false` (no leaf in 3D). Rooms: `show_label: false` hides the plan label (area still counted).
  Sliding doors: `slide: "left"|"right"` (leaf parks before the start / after the end; keep that
  stretch of wall free), `flip: true` (leaf on the other face of the wall).
  Windows and glass doors: `mullions` count, `frame_material`.
- **stairs**: straight runs. `dir` = direction of travel going **up**. `rise` defaults to the
  floor height, `from_z` lifts the start (second run of a U stair: make the landing a prop box
  and a second stair with `from_z`). Aim for risers 15–18 cm, treads ≥ 25 cm: `plan2d.py` warns otherwise.
- **voids**: holes in **this floor's slab**. Stairs from the floor below need a void here, and so do
  light wells and double-height spaces.
- **props**: boxes (`rect`, `h`, `z` offset, `material`) for massing furniture, or
  `{"kind": "model", "path": "assets/sofa.glb", "pos": [x,y,z], "rot": 90, "scale": 1}` to import
  a glTF / FBX / OBJ (path relative to house.json). Box props take an optional plan `label`
  and `sub` (a string or list of extra lines under the label, e.g. size and area).
  `plan: false` keeps a prop out of the 2D plan (3D only, e.g. a rack hung above a counter).

## Cameras (views)

```json
{ "id": "s03-living", "lens": 20,
  "from": [0.6, 5.4, 1.5], "to": [4.2, 11.0, 1.2],
  "shot": "Living room toward the light well",
  "exposure": 2.0 }
```

- One camera = one view = one image `<id>.png`. Don't add `end`: the video step was dropped
  (2026-12-11). `--keyframes` and `end` still work in `build_house.py` but are not used.
- `from` / `to` = eye position / look-at point. Eye height 1.5–1.6 m feels natural.
- Lens: 20–24 mm interiors (18 mm and wider makes rooms look bigger than they are), 24–28 mm
  exteriors, 35–50 mm details.
- Keep big foreground furniture out of the frame; it hides the room and the AI enlarges it.
- `exposure` overrides the automatic boost for cameras placed indoors.
- Auto cameras always exist: `_front` (street elevation) and `_aerial`.

## Plan schedules

`plan2d.py` tags every opening (C1… doors, S1… windows in Vietnamese; D1…/W1… in English) and
prints two tables beside the plan and in `areas.md`: openings (size, sill, panes, the spaces
it joins) and cabinets & fixtures (L × D × H, height above the floor).

- `openings[].tag`: optional fixed tag instead of the automatic one.
- `props[].schedule`: name for the fixture table when the prop has no `label` (e.g. the short
  side of an L sofa). Props with a `label` are listed automatically, grouped by name stem.
- `props[].z` ≥ 1.2 m marks an overhead piece (upper cabinets, racks): dashed in the plan, its
  label placed just in front of the counter it hangs over.
- `plan.schedules: false` turns the tags and tables off.

## Names for the AI step (`ai`)

`scripts/view_brief.py` turns house.json into an exact prompt per view. It describes things by
their `ai` field (English), falling back to `label` / `name`:

- `rooms[].ai`: e.g. `"open-air garden corridor (no roof, sunlight from the sky, stone paving)"`.
- `props[].ai`: e.g. `"refrigerator"`, `"open wooden wine-glass rack hung from the ceiling,
  wine glasses hanging under it (not a range hood)"`. Props with neither `ai` nor `label` are
  left out (backs, rods, helpers). Props named `name1`, `name2`… are counted as a group.
- `site.context[].ai`: existing buildings around the house.
- `roof.ai`, `facade_ai` (top level): exterior materials stated in words.

Write what the model would otherwise get wrong ("low, no tall cabinets", "not a range hood").

### Per-view notes (`cameras[].ai_notes`)

A list of English sentences added to that view's brief as "Note: ...". Use them to stop a
repeated mistake in a view, in positive terms: `"The far wall has only the kitchen cabinets and
one window; there is no door in it."`

### Consistency across views (`design_ai`, `finish`)

- `design_ai` (top level): `{"interior": [..], "exterior": [..]}`, one sentence per surface
  family, written from the client's tone reference. Every prompt repeats the matching list word
  for word.
- `props[].finish`: the material of that piece ("channel-tufted cream fabric sofa, low walnut
  plinth"). Give it to every prop seen from more than one camera, so the same sofa or kitchen is
  described identically in every view. Grouped props (`dining_chair1..8`) share one finish.
- Neither field affects Blender; they only feed `view_brief.py`.

## Material library (`build_house.py`)

`paint_white paint_warm paint_grey concrete exposed_concrete wood wood_light wood_floor
tile_light tile_dark terrazzo stone brick metal_dark metal_light fabric fabric_light plant
grass asphalt roof_tile glass`. Add your own under `materials`.
