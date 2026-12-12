# Prompt for Claude Design: redesign the "Nhà Tam Dân" design dossier page

Attach to the chat: `10-showcase/index.html` (current page), `08-final/contact-sheet.jpg` (the look of the photos) and `03-floorplan/plan-F1.png`.

---

## Role and goal

You are a senior art director and front-end designer for an architecture studio. Redesign the single-page web dossier of a real house design, **"Nhà Tam Dân"**, so it looks **artistic, contemporary and professional**, like the project page of a boutique architecture practice (think editorial portfolio, not a SaaS dashboard and not a template). The client opens it on a phone and on a laptop to review the design and to type construction unit prices.

The site is for the homeowner, family and the contractor. It must feel calm, warm and premium, and it must be effortless to read and use.

## Hard rules (do not break)

1. **All visible text is Vietnamese** (with correct diacritics). Keep the exact copy that is in the attached `index.html` unless I ask for a change. Decimal comma in numbers (13,1 m, 111,4 m²). Unit labels as given.
2. **Responsive, designed mobile-first.** It must look excellent at 390 px and at 1440 px, with no horizontal scroll. Test mentally at 390, 768, 1024 and 1440.
3. **Single static page**: plain HTML, CSS and vanilla JS. No frameworks, no build step. Images are the relative files in `img/` (listed below). Fonts only from Google Fonts. No other remote assets, no remote images.
4. **Keep the data contract so my generator keeps working.** The page is produced by a script that fills the template. Keep these placeholders exactly where they are used: `__TITLE__` (in `<title>`), `/*BOQ_DATA*/` (a JS `const G=[...]` array placed before the main script) and `__DATA__` (one JS object, schema below). Do not rename the data fields. All content rendering is done in JS from `D` and `G`; keep that approach.
5. **Keep the tabs and routing**: six tabs with hash routing and these ASCII hashes: `#tong-quan`, `#mat-bang`, `#khoi-3d`, `#goc-nhin`, `#anh-cuoi`, `#du-toan`. Default is `#tong-quan`. Hash changes switch the tab; back/forward must work.
6. **Keep the estimate tab fully functional** (details below). Do not change its element ids, its item ids, or the localStorage key `nhatamdan-boq-v1`: the client has already saved prices there.
7. The page runs in a sandboxed iframe: no `alert/confirm/prompt`, no downloads, no `window.open`. Clipboard writes only inside a click handler, wrapped in try/catch, with a visible fallback.
8. Accessibility: contrast AA, visible focus rings, buttons and tabs reachable by keyboard, `prefers-reduced-motion` respected, tap targets at least 44 px on mobile.
9. Performance: lazy-load images, reserve aspect ratios to avoid layout shift, keep total JS+CSS small.

## Design direction

- **Mood:** quiet luxury, warm modernism, Japanese-influenced restraint. Lots of air. Large, confident photography. Details that feel crafted.
- **Palette** (from the house itself): ivory `#f6f2ea`, paper `#fffdf9`, deep walnut `#4a2f1f`, cognac `#9a5b2e`, charcoal `#2a2118`, stone grey `#b9b3a8`, accent sage `#2f6b4a` used very sparingly. Black thin lines like the window frames. You may refine the exact values.
- **Type:** an elegant serif for display (Playfair Display, Cormorant or similar with Vietnamese support) paired with a clean sans for text (Be Vietnam Pro or similar). Verify every chosen font supports Vietnamese diacritics. Use a real type scale, tight leading on headlines, generous leading on body.
- **Layout language:** editorial grid, asymmetry where it helps, big numerals for key figures, thin hairline dividers, subtle architectural motifs (a plan-line grid, dimension ticks, a north arrow) used with restraint. No heavy shadows, no rounded-everything, no gradient blobs, no emoji, no stock icons.
- **Motion:** gentle and purposeful: soft fade/translate on tab change and on scroll-in, smooth image hover zoom, a refined lightbox transition. Nothing flashy.
- **Photography first:** photos are rendered interiors and exteriors in a warm ivory, walnut and grey-marble palette. Let them breathe: full-bleed hero, large cards, optional mixed-size gallery.

## Tab-by-tab brief

**Header / hero.** Full-bleed hero using the facade photo (`D.hero`), project name "Nhà Tam Dân" as a large serif title, one-line tagline (`D.tagline`), and the chips (`D.chips`). Then a sticky tab bar: on mobile a horizontally scrollable pill or underline bar that keeps the active tab centered; on desktop a refined, minimal nav. The sticky bar must not cover content when switching tabs.

**Tổng quan.** Make the key facts feel like an architectural fact sheet: big numerals for `D.stats` (area, floors, plinth level, rooms, walls, roof, doors, orientation). Then "Ý tưởng thiết kế" as an elegant pull-quote style paragraph. Then rooms (`D.rooms`), door schedule (`D.doors`, code badge such as S1, C3 in a thin red outline like on the plan), furniture and fittings (`D.props`). On mobile these tables become tidy stacked cards, never tiny scrolling tables. Then the material palette (`D.materials`, name + hex) as real swatches, the two design-language lists (`D.designIn`, `D.designOut`) and the version history (`D.versions`) as a quiet timeline.

**Mặt bằng.** The floor plan image (`D.plan`) is the star: large, on a clean paper background, tap or click opens a zoom view where it can be panned and zoomed (pinch and drag on mobile). Show the room table (`D.rooms`) beside it on desktop and under it on mobile. Mention that door codes match the schedule.

**Khối 3D.** `D.massing` is a list of `[imagePath, title, caption]`. Present as a refined gallery or a horizontally swipeable story. These are clay models, so style them as "model photographs".

**Góc nhìn.** `D.views` (each `{id,name,note,img}`) are the 3D blockout views. A gallery with numbering (01, 02, …), view name and note, opens in the lightbox.

**Ảnh hoàn chỉnh.** `D.finals` (each `{id,name,note,img,blender}`) are the final AI-designed stills. This is the showpiece: a magazine-style gallery (mixed sizes or a clean masonry), numbered, with captions. Lightbox with previous/next, keyboard arrows, swipe on mobile, and a toggle between the final image (`img`) and its 3D blockout (`blender`), ideally as a before/after slider or a clear two-state switch.

**Dự toán.** A construction cost estimate the client fills in. Keep it functional but make it feel designed and calm, not like a spreadsheet dump:
- Groups from `G` (id, name, items). Each item is `[id, name, unit, defaultQty, kind, basis]`; `kind` is `'m'` (measured, show badge "đo") or `'e'` (assumed, badge "tạm tính").
- Per line: include checkbox, name + basis note, unit, editable quantity, **unit price input** (formatted with `.` thousands separators, vi-VN, placeholder "nhập giá"), line total. The price inputs must be the visually obvious thing to fill in.
- Collapsible groups with a subtotal in the header. Summary cards that stay visible while scrolling (on desktop sticky under the tab bar; on mobile a compact bottom bar or top strip): direct cost, contingency + overhead + VAT, **grand total** (the hero number, large), cost per m² (base 111,35 m²).
- Percent inputs for contingency (default 5), overhead (0), VAT (0).
- Progress ("Đã có giá X / Y dòng"), toggle "Chỉ hiện dòng chưa có giá", expand all / collapse all, "Sao chép bảng (dán vào Excel)" (tab-separated, clipboard with textarea fallback), "Xoá hết giá" with a two-step confirm, and a bar breakdown of cost share per group.
- State saved in `localStorage` under key `nhatamdan-boq-v1` with the same structure as now: `{p:{id:price}, q:{id:qty}, off:{id:true}, open:{groupId:false}, pct:{c,o,v}}`. Must load fine if storage is unavailable.
- Reuse the existing calculation logic from the attached file; only restyle and restructure the markup and CSS.

**Footer.** Quiet disclaimer: "Đây là bản minh hoạ thiết kế. Kết cấu, điện nước và giấy phép cần kiến trúc sư, kỹ sư có chứng chỉ thực hiện." plus the current design version (`D.version`).

## Data contract

`D` has: `project`, `version`, `hero`, `tagline`, `chips[]`, `stats[[label,value,note]]`, `idea`, `rooms[{name,size,area,floor}]`, `totalArea`, `doors[[code,type,size,sill,panes,between]]`, `props[[name,qty,size,heightAboveFloor,room]]`, `materials[[name,hex]]`, `designIn[]`, `designOut[]`, `versions[[version,date,text]]`, `plan`, `lotText`, `massing[[img,title,caption]]`, `views[{id,name,note,img}]`, `finals[{id,name,note,img,blender}]`.

Images available in `img/`: `mat-bang.jpg` (plan, wide), `khoi-front.jpg`, `khoi-v00-exterior.jpg`, `khoi-aerial.jpg`, `khoi-cutaway-F1.jpg`, `goc-<id>.jpg` (12 blockout views) and `cuoi-<id>.jpg` (12 final stills), all 16:9 except the plan.

## Deliverable

One complete `index.html` (template form, with the three placeholders kept), plus a short note listing: the fonts used, the colour tokens, and anything in the data contract you had to change (the goal is none). Then verify yourself at 390 px and 1440 px: no horizontal scroll, no console errors, all six tabs render, the estimate computes totals correctly, the lightbox works with keyboard and swipe.
