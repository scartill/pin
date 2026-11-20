---
generated-by: "Plan Spec"
spec: docs/specs/multiple-workspaces.md
generated-at: 2026-11-20T09:23:33+02:00
status: resolved
round: 1
---

# Plan Questionnaire: Multiple workspaces support

- **Seed(s)**: `docs/seed/multiple-workspaces.md`
- **Refining notes**: None

## Round 1 — 2026-11-20

### Q1: CLI syntax for binding multiple workspaces with `install`
- **Why it matters**: Determines the Click option contract, help text, validation errors, and documentation examples for `pin-memory install`.
- **Recommended default**: Accept the `--workspace / -w` option multiple times (`-w team-a -w team-b`) using `multiple=True`. Do **not** support comma-separated values in a single option; keep the surface small.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q1 -->
    Applied default: repeated `-w/--workspace` flags with Click `multiple=True`.
    <!-- USER_INPUT_END:Q1 -->

### Q2: How should `recall` receive multiple workspace names?
- **Why it matters**: The MCP `recall` tool currently takes one optional `workspace` string. We need a stable contract for multiple workspaces without breaking existing callers.
- **Recommended default**: Keep the single `workspace: str | None` parameter and accept comma-separated workspace names (e.g. `"team-a,team-b"`). The tool description will document the comma-separated convention. Internally parse and normalise the list.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q2 -->
    Applied default: comma-separated workspace names inside the existing single-string `workspace` parameter.
    <!-- USER_INPUT_END:Q2 -->

### Q3: How should `pin` target multiple workspaces in one call?
- **Why it matters**: The `pin` tool uses a single `location` string ("workspace/<name>"). We need to decide whether to support multi-workspace pinning, and if so how.
- **Recommended default**: Allow comma-separated workspace names after the `workspace/` prefix, e.g. `location="workspace/team-a,team-b"`. Pin the factoid into every listed workspace. Continue to support the single-workspace form unchanged.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q3 -->
    Applied default: comma-separated workspace names after `workspace/` in the `location` parameter.
    <!-- USER_INPUT_END:Q3 -->

### Q4: Ordering and deduplication of recalled workspaces
- **Why it matters**: Users may pass duplicate workspace names or lists in different orders; the recall output order should be predictable and stable.
- **Recommended default**: Preserve the order in which workspace names are supplied, remove duplicates while keeping the first occurrence, then emit global factoids, each requested workspace's factoids in that order, and finally project factoids.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q4 -->
    Applied default: preserve supplied order, deduplicate keeping first occurrence, emit global → each requested workspace → project.
    <!-- USER_INPUT_END:Q4 -->

### Q5: `pin-memory show` and the active workspace set
- **Why it matters**: The seed says `show` should continue to list every workspace but group the active ones clearly. We need to choose how `show` learns the active set and what the output looks like.
- **Recommended default**: Do **not** change `show` output. It already lists all workspaces; introducing an "active" concept would require `show` to read `AGENTS.md` or a separate config file and is out of scope for this change. Instead, keep `show` listing all existing workspaces with their factoids.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q5 -->
    Applied default: no changes to `show` output.
    <!-- USER_INPUT_END:Q5 -->

### Q6: Persistence of the active workspace set
- **Why it matters**: The binding created by `install` could be the only record, or we could also persist it in a project config file for other commands to reuse.
- **Recommended default**: Store the active workspace set only in the `AGENTS.md` fragment. Do not introduce a new project config file. Commands that need the set read it from the fragment or receive it explicitly via arguments.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q6 -->
    Applied default: active workspace set stored only in the `AGENTS.md` fragment.
    <!-- USER_INPUT_END:Q6 -->

### Q7: AGENTS.md fragment wording for multiple workspaces
- **Why it matters**: The current fragment says "The Pin workspace for this project is `X`." With multiple workspaces the instruction must be clear and machine-readable enough for an agent.
- **Recommended default**: Use an inline list: "The Pin workspaces for this project are `team-a`, `team-b`." Keep the existing recall instruction unchanged; an agent can pass the comma-separated list to `recall(workspace)`.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q7 -->
    Applied default: plural phrasing with inline backtick list for multiple workspaces; singular phrasing preserved for one workspace.
    <!-- USER_INPUT_END:Q7 -->

### Q8: Behaviour when a requested workspace does not exist
- **Why it matters**: With multiple workspaces, some names may have no stored directory yet or no factoids. We must decide whether to fail, warn, or skip.
- **Recommended default**: Match current behaviour: skip silently. `recall` returns only the factoids that are actually present; missing workspaces contribute nothing. `show` already ignores empty workspaces for display.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q8 -->
    Applied default: missing workspaces are skipped silently.
    <!-- USER_INPUT_END:Q8 -->

### Q9: Backwards compatibility guarantees
- **Why it matters**: Existing scripts, MCP clients, and `AGENTS.md` fragments rely on single-workspace behaviour. Any regression would be disruptive.
- **Recommended default**: Preserve exact single-workspace behaviour: one `-w` value, one `workspace/<name>` location, or one `workspace` argument to `recall` produces the same output and messages as today. Multi-workspace features are strictly additive.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q9 -->
    Applied default: single-workspace behaviour remains identical to the current release.
    <!-- USER_INPUT_END:Q9 -->

### Q10: Version and changelog handling
- **Why it matters**: A new feature warrants a version bump and changelog entry. We need to decide whether to include this in the implementation task set.
- **Recommended default**: Bump the minor version (e.g. `0.3.1` → `0.4.0`) and add a `CHANGELOG.md` entry describing multiple-workspace support as part of the implementation.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q10 -->
    Applied default: minor version bump and `CHANGELOG.md` entry.
    <!-- USER_INPUT_END:Q10 -->

## Assumptions (applied if questions were left at their defaults)

- `install --workspace` will use Click `multiple=True` and require repeated flags; no comma-separated single-value form.
- `recall` and `pin` use comma-separated values inside their existing single-string parameters to avoid changing the MCP tool signatures.
- Workspace order is preserved, duplicates are removed keeping the first occurrence, and missing workspaces are skipped silently.
- The active workspace set is stored only in `AGENTS.md`.
- `show` output is unchanged.
- Single-workspace behaviour is fully backwards-compatible.
- Version will receive a minor bump with a changelog entry.
