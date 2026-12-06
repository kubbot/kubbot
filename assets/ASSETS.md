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
grooves are drawn from paths. The cover layers chromatic slices, a projected
mesh tilt, a transient window and a traveling scan over a single 3.2-second boot.
Browsers requesting reduced motion show the locked frame immediately. The SVGs have titles and descriptions and load without scripts, external fonts,
or remote resources. The three pictures carry text alternatives in the README.

Edit the palette and layout in `scripts/render-workflow.py`, then commit both the
generator and its output. `scripts/update-readme.sh` remains a compatible entry
point for diagram generation; it no longer rewrites the README.

## Build your own

| 组件 | 怎么接起来 |
| :--- | :--- |
| **任务入口** | 在 issue 中写清目标、约束和验收标准，再让 Agent 读取相关源码与官方文档。 |
| **可复用方法** | 从 [Agent Kit](https://github.com/cubxxw/agent-kit) 整理 Skills 和项目指令，让不同 Agent 使用一致的方法。 |
| **工具与执行** | 通过 [MCP](https://modelcontextprotocol.io/docs/getting-started/intro) 连接需要的工具，在独立分支或 worktree 中实施变更。 |
| **验证与交付** | 用 [GitHub Actions](https://docs.github.com/en/actions/get-started/understand-github-actions) 跑适用检查，把改动、证据和未验证项一起放进 PR。 |
| **经验回流** | 核对实际结果后记录教训，让后续任务少走一次弯路。 |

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
