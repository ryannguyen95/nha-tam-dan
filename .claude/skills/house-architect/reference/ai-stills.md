# AI interior stills — one image per view, generated in Gemini

The Blender view is accurate but looks like grey boxes. An image model turns it into a furnished,
photographic interior. It only sees a 2D picture: it copies the box shapes it is shown and
**guesses** whatever it is not told (what a box is, what is behind a glass wall, how many panes a
window has). Every layout error on Nha Tam Dan (2026-12-11/12) came from a guess:

- Fridge moved to the other wall, tall cabinets added along a wall that only has base cabinets.
- Wine-glass rack drawn as a range hood.
- A courtyard invented outside the hallway glass; a living room drawn behind the bedroom glass.
- A 3-panel glass wall drawn with 2 panels; a ground-level corridor turned into a balcony.
- Room inflated: taller ceiling, floor-to-ceiling windows, longer sofa (no numbers in the prompt).
- Roof drawn as asphalt shingles instead of flat tiles.

So the prompt is generated from house.json, not written by hand: `scripts/view_brief.py`.

## 1. Inputs

- `$V/06-views/<id>.png`: the approved Blender view, one per view.
- **Reference images from the client**: one colour/mood reference (palette and finishes of the
  whole house) plus any references they want for specific rooms. Copy them into
  `$V/07-stills/refs/` with clear names (`tone.jpg`, `kitchen-1.jpg`, …) and write in
  `$V/07-stills/refs/README.md` which views each one applies to. Ask the client for them before
  generating; don't invent references.
- English names in house.json: give every room and every prop that matters an `ai` field
  (`"ai": "refrigerator"`, `"ai": "open wooden wine-glass rack hung from the ceiling, wine
  glasses hanging under it (not a range hood)"`), plus `roof.ai` and `facade_ai` for
  exteriors. Props without `ai` or `label` are left out of the brief.

## 2. Brief per view

```bash
python3 $S/view_brief.py --spec $V/house.json --cameras s01-facade,s02-...,s08-aerial \
  --out $V/07-stills/briefs.md
```
For each view it writes: the room and its real size and ceiling height; every prop in frame,
left to right, near/far, with its real size and a grouped count ("8 × dining chair"); every
opening in frame with size, sill, pane grid and **what is behind it**; the exact opening count;
existing buildings in frame. Read each brief next to its Blender image before using it: if a
line is wrong, fix house.json (`ai`, `label`), not the brief.

## 3. The prompt (one per view)

Generate the ready-to-paste prompts, anchors first:
```bash
python3 $S/view_brief.py --spec $V/house.json --prompts \
  --cameras s03-living,s01-facade,<the other views> \
  --ref "refs/tone.png:colour, material and mood reference for the whole house: follow its palette, finishes and lighting" \
  --anchor "s03-living:s03-living__v1.png" --anchor "s01-facade:s01-facade__v1.png" \
  --out $V/07-stills/prompts.md
```
Each block names the images to upload, in order, and holds the full prompt below.

**Consistency.** Separate chats share nothing, so the same sofa drifts between views unless
three things hold: (1) the same `design_ai` block in every prompt, (2) the same `finish` words
for every repeated item, (3) an **approved anchor still** (`--anchor`) uploaded as the last image
of every other view of the same kind (interior / exterior). Generate and approve the anchors
before anything else; if an anchor is redone, redo the views that used it.

Structure of each prompt:

```
Image 1 is an accurate 3D blockout of a real house design. Keep its camera angle, walls,
openings and furniture positions EXACTLY. The boxes are placeholders: redesign each one as real,
detailed furniture. Do not copy box shapes.
Image 2 is the colour and material reference for the whole house: follow its palette, finishes
and mood. <Images 3+: what each reference shows and what to take from it.>

Image 3 (anchor) is an already approved render of this SAME house. Every item, material and
finish in both images must look identical. Do not copy its camera angle.

<the view's brief from briefs.md, with "Finish:" per item>

Design language of the whole house (identical in every view):
<design_ai lines>

You may freely design furniture style, materials, lighting, decor, plants and art, as long as
the layout, counts and sizes above stay true. Photorealistic interior design photography,
16:9, same framing as Image 1. No people, no text, no watermark.
```

## 4. Driving Gemini from Claude in Chrome

1. One **new chat per view** (`https://gemini.google.com/app`, "New chat"). Several views in one
   chat leak room functions into each other.
2. Upload without the native dialog: `find` "file upload input" → use the hidden `file-input`
   ref with `file_upload`, in this order: Blender view, tone reference, room references.
   Check the thumbnails appear before typing.
3. Click the prompt box, type the prompt, check it with a screenshot, send.
4. Wait for the image (30–90 s), then read it in a screenshot and compare with the Blender view.
5. Save: Gemini's download button saves `Gemini_Generated_Image_*.png` in `~/Downloads`
   (**ask the client once per session before downloading files**). Move it to
   `$V/07-stills/<id>__v<N>.png`. Gemini returns about 1344 × 756; say so if the client needs
   print size (upscale separately).
6. Fix in the **same chat** with one short correction ("The refrigerator must be on the right,
   between the peninsula and the sink window. Keep everything else."), then save as `__v<N+1>`.
   At most 2 corrections per view; after that, report it to the client with the remaining error.

Never sign in, never type passwords, never buy or upgrade a plan. If Gemini asks for any of that,
stop and ask the client.

### Speed: parallel tabs, not many images in one prompt

Do **not** ask for several views in one message or one chat. The first try (9 views in one
prompt, 2026-12-12) had the worst layout errors: the model splits its attention, mixes rooms
and invents things. Instead run **3–4 chats at the same time**, each in its own browser tab
(`tabs_create_mcp`), each with one view and one image:

1. Anchors first (2 tabs). After the client approves them, send the remaining views in waves
   of 3–4 tabs.
2. Put the prompt on the clipboard with `pbcopy < prompt.txt` and paste with `cmd+v`
   (typing 5 000 characters is slow). Only one prompt can be on the clipboard at a time: paste
   it into its tab **before** copying the next.
3. Per tab: navigate to `/app` → `find` the first "file-input in uploads" ref → `file_upload`
   (view, tone, anchor) → click the prompt box → `cmd+a` (Gemini restores old drafts, this
   clears them) → `cmd+v` → screenshot to check → click send. The send button moves up about
   36 px when a "Connect Google apps" banner is shown, so look at the screenshot before clicking;
   if a dialog offers to connect Google apps choose "Use without content apps".
4. Generation takes about 20 s, so while one tab renders, set up the next. When an image is
   ready: hover it, click the download icon (top right of the image), then
   `mv "$(ls -t ~/Downloads/Gemini_Generated_Image_*.png | head -1)" $V/07-stills/<id>__v<N>.png`.
5. Close the tabs you opened when done.

Ten views take about 10 minutes this way.

## 5. Inspect every image yourself (mandatory, before showing the client)

The model gets the big things right and the small things wrong: a door moved to another wall,
a cabinet that runs to the ceiling, a duplicated window. Do not judge by overall feeling. For
each image:

1. `bash $S/compare_still.sh $V/06-views/<id>.png $V/07-stills/<id>__v<N>.png /tmp/<id>`
   gives a side-by-side (`-compare.png`) and four 2× zooms of the still. **Read the compare
   image and all four zooms**; look at the zones, not the whole.
2. Walk the view's brief line by line, and for each line find that thing in the still:
   - **Openings**: count; **which wall each one is in** (far wall vs the left/right side wall
     seen at an angle: the brief says which); pane grid; sill height; what is behind it.
   - **Furniture and appliances**: present, once, same left/centre/right and near/far place,
     same orientation (which way the long side runs), same count (chairs, beds, stools).
   - **Built-ins**: heights (upper cabinets hang 1.5–2.4 m, not to the ceiling; base 0.9 m;
     nothing floor-to-ceiling unless the brief says so), what sits on each wall.
   - **Room**: ceiling height and width look like the brief, not bigger.
   - **Invented things**: a door, window, balcony, stair, column, second appliance or any
     room the brief does not list. Check each wall and each corner.
   - **Duplicates**: two doors where there is one, two fridges, two windows over one sink.
3. Write each finding to `$V/07-stills/review.md` as one row: view, severity (wrong layout /
   wrong detail / style only), what the still shows, what it must show (quote the brief).

Reject for any of: opening count, wall, size or pane grid wrong; something behind glass is the
wrong space; big furniture moved, missing, duplicated or the wrong type; kitchen layout or
heights wrong; room inflated; camera angle changed; roof or facade contradicting `roof.ai` /
`facade_ai`; people, text, extra watermarks. Furniture style, colour, decor and lighting that
differ from the boxes are **expected**.

## 6. Correct precisely

One message per image, in the same chat, with numbered fixes. Each fix says what the image
shows now, what it must show (size, wall, position from the brief), and ends with "keep
everything else identical":

```
Fix 1. The glass door on the left is drawn in the FAR wall, facing us. It belongs in the LEFT
SIDE wall, seen at a steep angle as a narrow strip at the left edge. The far wall has only the
kitchen cabinets and one window. Remove the door from the far wall.
Fix 2. The upper cabinets run to the ceiling. They hang from 1.5 m to 2.4 m above the floor
(ceiling is 3.2 m): leave about 0.8 m of plain wall above them.
Keep everything else identical: camera, furniture, materials, light.
```
If the same error survives 2 corrections, stop editing: fix the cause (add a line to that
camera's `ai_notes` in house.json, e.g. `"The far wall has only the cabinets and one window;
there is no door in it."`, or sharpen a prop's `ai`), regenerate the brief and prompt, and
generate the view again in a **new chat**. Save each take as `__v<N+1>`.

## 7. Cross-view consistency (after all views pass step 5)

Views are generated in separate chats, so the same object can drift. Build the map of what
shows where:
```bash
python3 $S/view_brief.py --spec $V/house.json --cameras <view ids> --matrix --out $V/07-stills/matrix.md
```
For every item that appears in 2+ views (sofa, kitchen, dining table, TV wall, windows, doors,
floor, curtains, steps, roof), open those images and compare them against the anchor:

- **Same design**: shape, colour, material, finish, size, count. One sofa, one coffee table, one
  kitchen, one floor in every view.
- **Same place**: neighbours agree across views. If the sink is under the window in one view it
  is under the window in all; the fridge sits between the peninsula and the sink wall everywhere.
- **No contradiction**: a spot never holds two different things (a door in one view and a
  window or cabinet in another; a plant here and a lamp there). Walls with openings show the
  same openings from both sides.
- **Same light and grade**: warm interior light, same time of day outside.

Record one row per item in `$V/07-stills/consistency.md` (item, views checked, verdict, which
view deviates). Fix the deviating view (never the anchor) with a correction that names the
anchor ("the sofa must be the same cream channel-tufted L-shaped sofa as in Image 3"). If an
anchor itself is wrong, fix it first and redo every view that used it.

## Alternative: Hailuo (MiniMax H3 Image)

Works the same way (hidden `file-input`, one ref image, count 1, 16:9, 4K) and returns 5472 ×
3072, but costs 3 credits per image and the free plan adds a watermark. Use it only when the
client asks for 4K output and has credits. Never buy credits for them.
