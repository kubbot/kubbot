<picture>
  <source media="(max-width: 600px)" srcset="assets/workflow/overview-mobile.svg">
  <img src="assets/workflow/overview.svg" alt="Funk You · Kubbot AI workflow: a clear intent and relevant context feed agent execution; connected tools support the work; delivery includes a change and its evidence." width="100%">
</picture>

把想法变成可以检查的成果。先给 Agent 目标、上下文和验收条件，再让它调用工具完成任务。交付时一起看改动、测试和实际验收。

[执行流程](#one-task-end-to-end) · [上下文架构](#context-that-compounds) · [搭建入口](#build-your-own)

## One task, end to end

任务从验收标准开始，在隔离分支上实施，最后把改动与证据一起交到 PR。检查失败就回到构建；发布和真实使用验收各自保留状态。

<picture>
  <source media="(max-width: 600px)" srcset="assets/workflow/execution-mobile.svg">
  <img src="assets/workflow/execution.svg" alt="Task lifecycle: scope the goal and acceptance criteria, build in an isolated branch, verify with tests and review, then deliver a PR with evidence. Failed checks return to build. Release and real-world acceptance are separate checks." width="100%" loading="lazy">
</picture>

## Context that compounds

文档和仓库提供事实，Skills 说明方法，MCP 连接工具。记忆只保留经过核对的经验，下一次任务按需取用；重要取舍和高影响操作由人裁决。

<picture>
  <source media="(max-width: 600px)" srcset="assets/workflow/context-mobile.svg">
  <img src="assets/workflow/context.svg" alt="Context architecture: sources, reusable skills, and reviewed memory supply relevant context to an agent. MCP connects tools. Verified work produces evidence, and reviewed outcomes feed lessons back into memory." width="100%" loading="lazy">
</picture>

## Build your own

| 组件 | 怎么接起来 |
| :--- | :--- |
| **任务入口** | 在 issue 中写清目标、约束和验收标准，再让 Agent 读取相关源码与官方文档。 |
| **可复用方法** | 从 [Agent Kit](https://github.com/cubxxw/agent-kit) 整理 Skills 和项目指令，让不同 Agent 使用一致的方法。 |
| **工具与执行** | 通过 [MCP](https://modelcontextprotocol.io/docs/getting-started/intro) 连接需要的工具，在独立分支或 worktree 中实施变更。 |
| **验证与交付** | 用 [GitHub Actions](https://docs.github.com/en/actions/get-started/understand-github-actions) 跑适用检查，把改动、证据和未验证项一起放进 PR。 |
| **经验回流** | 核对实际结果后记录教训，让后续任务少走一次弯路。 |

<sub>封面和架构图由本仓库生成，含桌面和窄屏版本。[查看图源与生成方式](assets/ASSETS.md)。</sub>
