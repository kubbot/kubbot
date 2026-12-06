# Assets

## Workflow diagrams

Funk You uses a vector cover (`overview`) and two circuit diagrams (`execution` and
`context`) under `workflow/`. Each picture selects a narrow composition at
600px. The artwork uses a black background in both GitHub themes.

Regenerate from the repository root:

```sh
python3 scripts/render-workflow.py
python3 scripts/render-workflow.py --check
```

The generator uses Python's standard library. The wordmark and projected record
grooves are drawn from paths. The cover's scan runs once when the browser allows
motion. The SVGs have titles and descriptions and load without scripts, external fonts,
or remote resources. The README includes equivalent text and image alternatives.

Edit the palette and layout in `scripts/render-workflow.py`, then commit both the
generator and its output. `scripts/update-readme.sh` remains a compatible entry
point for diagram generation; it no longer rewrites the README.

## Icon

| Variant | File | Usage |
|---------|------|-------|
| Blue Transparent | `icon/blue 透明.png` | Primary logo |
| Blue White BG | `icon/blue 白.png` | Light themes |
| Blue Black BG | `icon/blue 黑.png` | Dark themes |
| Red Transparent | `icon/red 透明.png` | Accent/Alert |
| Red White BG | `icon/red 白.png` | Light themes |
| Red Black BG | `icon/red 黑.png` | Dark themes |

## Logos

- `logo/openim/` - OpenIM project branding
- `logo/openkf/` - OpenKF project branding

---

**Copyright:** OpenKF logo designs by @Xx(席欣). All rights reserved.
