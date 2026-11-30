---
status: accepted
---

# Agents drive Helium, never Chromium

## Context

Helium is the browser on this machine (`BROWSER` in `40-browser`, the desktop
override in ADR-0053). Nothing told agents so. Fleet lanes kept launching
Chromium: raw `chromium --user-data-dir=...` for headed walks, and
agent-browser's bundled Chrome for headless ones. Chromium is only installed as
a side effect of the Omarchy theming policy (ADR-0053), not as a choice.

## Decision

- **agent-browser** uses Helium. `AGENT_BROWSER_EXECUTABLE_PATH=/usr/bin/helium-browser`
  is exported session-wide from `.config/uwsm/env.d/40-browser`. Checked
  headless on 2026-11-30.
- **Headed test walks** run `helium-browser --user-data-dir=<mktemp -d>`. The
  profile is always a throwaway directory, never Austin's profiles, and is
  deleted afterwards.
- **Never** launch `chromium` or agent-browser's bundled Chrome.
- The rule is repeated in `~/.agents/AGENTS.md`, which every agent reads, because
  this ADR is not read by agents working in other repos.

## Consequences

- The variable reaches processes started after the next login. A running agent
  that needs it now sets it inline.
- If Helium's package path changes, update `40-browser` and the line in
  `AGENTS.md` together.
