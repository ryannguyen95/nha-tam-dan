# Nhà Tam Dân

Single-storey house design: floor plan, 3D massing, Blender views, AI interior stills, cost estimate and a showcase site.

- Design source of truth: `output/version<N>/house.json` (current version in `output/STATUS.md`).
- Showcase site (one link, phone and desktop): https://ryannguyen95.github.io/nha-tam-dan/
- The site is built from `output/<current version>/10-showcase/` and deployed by `.github/workflows/pages.yml` on every push to `main`.
- Tooling lives in `.claude/skills/house-architect/` (Blender headless build, plan renderer, showcase builder, deploy script).
- Blender files (`*.blend`) and animatics are not committed; regenerate them from `house.json`.
