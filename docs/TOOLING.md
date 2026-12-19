# Skills and MCP audit

Which agent tools to use on Miraaz, and which to keep out. The audit covers what is installed on the owner's Claude Code setup on 20 Dec 2026. Scope every tool to the job. Do not connect a server that this project does not need.

## Use

| Tool | Kind | Use it for |
|---|---|---|
| `agent-skills:test-driven-development` | Skill | Fixture-first reducer and cue-policy work |
| `agent-skills:incremental-implementation` | Skill | Moving baseline modules into `server/` one at a time |
| `agent-skills:security-and-hardening` | Skill | WebSocket input validation, local-only binding, secrets check |
| `agent-skills:debugging-and-error-recovery` | Skill | Live-path failures (ASR, agent timeouts) |
| `agent-skills:frontend-ui-engineering` | Skill | Recorder and recipe screens |
| `design:accessibility-review` | Skill | Accessibility gate before the video |
| `design:ux-copy` | Skill | Hindi and English prompts, consent text |
| `code-review` | Skill | Review each PR before merge |
| `run` | Skill | Launch the app and check a change in the real UI |
| `humanizer` | Skill | README and submission write-up |
| GitHub MCP | MCP | Branches, PRs, issue tracking on this repo only |
| Claude in Chrome | MCP | Drive the local UI at `127.0.0.1` for testing. Never for submitting the form. |
| claude-artifacts | MCP | Private design and status pages for the team |

## Which Claude model

Use Opus (`claude-opus-5-5`) for design and judgment, Sonnet (`claude-sonnet-5-5`) for most implementation, and Haiku (`claude-haiku-5-5`) for mechanical work that a command can check. Each task's model is in the Model column of `TEAM.md`. The rules for moving a task up or down are in `PLAN.md` § 2. Switch with `/model opus|sonnet|haiku`, or set `model:` in a subagent's frontmatter (the role files in `.claude/agents/` set defaults). These models are coding assistants only. Miraaz itself runs the local Qwen model through Strands.

## Keep out of this project

| Tool | Why |
|---|---|
| Neon MCP | No cloud database. SQLite only (D-006). Neon write tools are destructive. |
| Gmail, Google Drive, Instagram MCPs | Not needed. Family data must not leave the laptop. |
| Bright Data skills | No scraping. The recipe references are fixed in `references/`. |
| SEO skills | Not relevant to the build. |
| `claude-api` skill | Miraaz uses Strands with a local model, not the Claude API. |
| Unity and game skills | Not relevant. |

## Not found on this setup

The reel that suggested this scaffold names "Ponytail" and "RTK". Neither is installed here. Do not add them without the owner's approval.

## Project-scoped MCP

None is configured. If the team adds one, put it in a project `.mcp.json` with only the servers above, and record the decision in `DECISIONS.md`.
