---
draft: false
consumed: true
consumed-at: 2026-11-20T09:35:49+02:00
generated-by: "Seed"
source: inline
generated-at: 2026-11-20T09:11:59+02:00
---

# Multiple workspaces support

## Intent

Users need to work with more than one workspace at a time. Right now every project is bound to a single workspace, `recall` accepts only one workspace name, and `pin` can only target one workspace at a time. We want Pin Memory to support a set of active workspaces so that a project or session can draw from, and contribute to, multiple named collections simultaneously.

## Key examples

- A user has both a `work` and a `personal` workspace. One project should recall factoids from both.
- A team member contributes to two team contexts and wants `pin-memory install -w team-a -w team-b` to bind the project to both workspaces in `AGENTS.md`.
- A factoid relevant to several workspaces should be storable to all of them without multiple tool calls.
- `pin-memory show` continues to list every workspace, but groups the active ones clearly.

## Expected CLI and tool behaviour

- `pin-memory install --workspace <name>` should accept the option multiple times, or accept a comma-separated list, documenting the active workspace set in `AGENTS.md`.
- `recall` should be able to receive multiple workspace names and return global factoids, then each requested workspace's factoids, then project factoids, in a stable order.
- `pin` should remain backward compatible with a single `"workspace/<name>"` location, while also accepting a way to pin one factoid to multiple workspaces.
- Duplicate workspace names are normalised and ignored.
- Existing single-workspace flows keep working exactly as they do today.

## Follow-up

- Update `README.md` and OpenWiki docs with multiple-workspace examples.
- Add/extend unit tests for multi-workspace pin, recall, `show`, and `install`.
- Bump the version and add a `CHANGELOG.md` entry.
