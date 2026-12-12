# output/

One folder per design version. Every change request from the client creates a new
`version<N+1>/` (copied from the previous one, then regenerated); older versions are never edited.
The current version and the history are in `STATUS.md`.

```
output/
├── STATUS.md          current version, step status, decisions log
├── version1/
│   ├── house.json     source of truth for this version
│   ├── CHANGES.md     (version2+) what changed and why
│   ├── 01-brief/      brief.md, refs/
│   ├── 02-program/    program.md
│   ├── 03-floorplan/  plan-<floor>.svg/.png, areas.md
│   ├── 04-massing/    clay renders, cutaways, house.blend
│   ├── 05-renders/    final stills, materials.md
│   ├── 06-keyframes/  shotlist.md, <shot>__start/__end.png, animatic.mp4
│   ├── 07-clips/      prompts.md, <shot>.mp4, takes/
│   └── 08-final/      house-tour.mp4, contact-sheet.png
└── version2/ …
```
