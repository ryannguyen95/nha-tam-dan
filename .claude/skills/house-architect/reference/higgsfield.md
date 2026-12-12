> **Not used since 2026-12-11.** The skill makes one AI still per view instead of video
> (see `ai-stills.md`). Kept only as research in case video comes back.

# Higgsfield — getting the best video out of the keyframes

Higgsfield is image-to-video. It does **not** know the house; it invents whatever is not in
the frames. Our job is to give it frames so complete and so close together that it has
nothing to invent. (Researched 2026-12-11. Sources at the bottom; most are practitioner
guides, so re-check model names in the Higgsfield UI.)

## The method: Start & End Frame per shot

1. One shot = one camera move = one pair `<id>__start.png` + `<id>__end.png` from Blender.
2. In Higgsfield: Cinema Studio (or a Kling / other model that offers start + end frame) →
   upload start, upload end → short prompt → 5 s (3–6 s) → generate 2–3 takes → keep the best.
3. Start & End Frame needs a **Pro or higher** plan.

## Frame rules (enforced when rendering keyframes)

- Same lens, same light, same time of day, same materials in both frames. A lighting difference
  causes flicker and a lens change breaks the move.
- Small move between frames: 0.5–2 m of travel, at most ~25° of rotation.
- The aspect ratio of the start frame decides the clip. Pick 16:9 or 9:16 at the brief and keep it.
- Render at full resolution (1920 × 1080 or more), final mode, ≥ 256 samples, no noise.
- Furnish the room. Empty boxes become empty-looking videos, or the AI fills them with random furniture.

## Prompt template

Keep it short: **one camera move + one light cue + guards**. Do not describe furniture or
finishes; the frames already show them.

```
slow cinematic <MOVE>, <LIGHT>, stable camera, realistic architecture,
no people, no text, no warping, no new objects
```

| Shot | MOVE | LIGHT |
|---|---|---|
| Facade approach | dolly forward toward the house | warm late-afternoon sun |
| Reveal a room | slow pan right revealing the room | soft daylight through the windows |
| Stair / light well | crane up along the stair | sunlight falling through the skylight |
| Bedroom | gentle push in | morning light, sheer curtains moving slightly |
| Aerial | slow orbit around the house | golden hour |
| Dusk exterior | static, lights turning on | blue hour, warm interior glow |

## Checking each take (reject if any)

- Walls bend, doors/windows move or multiply, stair step count changes.
- New objects appear (people, cars, furniture not in the frames), or text and signs show up.
- Flicker in lighting, or the material changes mid-clip.
- The move doesn't match the end frame (the model ignored it).

## Optional: AI look pass on the stills

Blender's final render is clean but "CG". You can photo-enhance the keyframes with an image
model before video (Higgsfield's image tools or similar). **Enhance start and end with the same
prompt and settings, then compare them side by side.** If the two enhanced frames disagree
(different furniture, different window), use the raw renders instead. Geometry accuracy beats prettiness.

## Final assembly

- Save clips as `$V/07-clips/<shot-id>.mp4`, the same id as the camera.
- `scripts/stitch.py` crossfades them in order. Add text, logo and address in the editor
  (or CapCut / DaVinci), **never** through the AI.
- Optional: upscale with Topaz Video AI before stitching. Label it "AI-generated visualization"
  if it is shown to buyers.

## Automation

If this session has Higgsfield MCP tools (look for `higgsfield` in the tool list), use them to
upload frames and generate. Otherwise prepare `$V/07-clips/prompts.md` and have the client
generate in the web UI, then drop the downloaded clips into `$V/07-clips/`.

Sources: higgsfield.ai/blog/Kling-Start-End-Frames · higgsfield.ai/blog/A-Guide-to-Kling-Turbo-Start-End-Frame ·
higgsfield.ai/blog/Storytelling-with-Start-End-Frames-by-Higgsfield · higgsfield.ai/cinematic-video-generator ·
michydev.com/ai-real-estate-video-tours-my-exact-workflow · maggi.homes/blog/how-to-use-higgsfield-for-real-estate-walkthrough-videos
