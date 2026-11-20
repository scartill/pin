---
generated-by: "Plan Spec"
source: docs/seed/multiple-workspaces.md
generated-at: 2026-11-20T09:35:49+02:00
status: critiqued
critiqued-revision: 483b0bc1c0c59c06c0a424d8bbc01d948f175228
---

# Full Spec: Multiple workspaces support

## Problem Statement

Pin Memory currently treats workspaces as mutually exclusive contexts: a project is bound to exactly one workspace, `recall` accepts only one workspace name, and `pin` can write a factoid to only one workspace at a time. Users need to work with a *set* of active workspaces simultaneously — for example, recalling factoids from both a `work` and a `personal` workspace, or pinning a factoid to several team contexts at once. The feature must be additive: existing single-workspace workflows must keep producing identical results.

## Requirements

### Functional requirements

1. **`pin-memory install` binds multiple workspaces.**
   - The `--workspace / -w` option accepts repeated flags: `pin-memory install -w team-a -w team-b`.
   - Comma-separated values in a single flag are **not** supported; passing a value containing commas, path separators (`/`, `\`), `..`, or only whitespace fails with a clear CLI error.
   - Repeated `-w` values are stripped of surrounding whitespace and deduplicated while preserving first-seen order.
   - The generated `AGENTS.md` fragment records the whole active set in a stable order.

2. **`recall` supports multiple workspaces.**
   - The MCP `recall` tool keeps its single `workspace: str | None` parameter.
   - A caller may pass a comma-separated list: `"team-a,team-b"`.
   - Whitespace around workspace names and empty entries are tolerated and normalised away.
   - Each non-empty workspace name is validated against path traversal (rejecting `/`, `\`, and `..` segments with a clear error).
   - Output order is: global factoids → each requested workspace's factoids in the supplied order → project factoids.
   - Duplicate workspace names are deduplicated while preserving the first occurrence.
   - Workspaces with no stored directory or factoids contribute nothing.

3. **`pin` supports multi-workscope pinning.**
   - The `location` parameter continues to accept `"workspace/<name>"` for a single workspace.
   - It also accepts `"workspace/<name1>,<name2>,…"` to write the same factoid into every listed workspace.
   - Each workspace name is stripped of surrounding whitespace; any empty name or invalid name (containing `/`, `\`, or `..`) causes a clear error.
   - Duplicate workspace names are deduplicated while preserving first-seen order.
   - `factoid_name` and all parsed workspace names are validated *before* any directory is created or file is written, so invalid input leaves no partial writes.
   - On success, single-workspace calls preserve `"Factoid '<name>' pinned to '<location>' successfully."`; multi-workspace calls return a single message enumerating each affected workspace (e.g. `"Factoid '<name>' pinned to 'workspace/<w1>', 'workspace/<w2>' successfully."`).

4. **`pin-memory show` is unchanged.**
   - It continues to list all existing workspaces, regardless of active-set membership.

5. **Active set persistence is limited to `AGENTS.md`.**
   - No new project config file is introduced.
   - Other commands receive workspace sets explicitly via arguments.

### Acceptance criteria

- Running `pin-memory install -w alpha -w beta` writes a fragment containing "The Pin workspaces for this project are `alpha`, `beta`." and replaces an existing single-workspace fragment.
- Re-running `pin-memory install -w alpha` replaces the multi-workspace fragment with a single-workspace one reading "The Pin workspace for this project is `alpha`."
- `recall("alpha,beta")` returns content from global, then `alpha`, then `beta`, then project scopes, skipping any workspace that has no directory.
- `recall("alpha")` and `recall("alpha,alpha")` produce identical output.
- `pin("note", "content", "workspace/alpha,beta")` creates the same factoid in both `~/.scartill/pin/workspaces/alpha/` and `~/.scartill/pin/workspaces/beta/`.
- `pin("note", "content", "workspace/alpha")` behaves exactly as it does today.
- Existing tests that exercise single-workspace `install`, `recall`, and `pin` continue to pass without modification.

## Background

The codebase is a small Python package built around a single module, `src/pin_memory/server.py`, which contains:

- `MemoryManager`: handles directory resolution, pinning, recalling, and listing.
- `pin-memory` CLI via `click`: commands are `show`, `install`, and `mcp`.
- MCP server via `FastMCP`: exposes `pin` and `recall` tools.

Relevant existing behaviours:

- `_get_dir(location)` maps `"global"`, `"project"`, and `"workspace/<name>"` to filesystem paths.
- `pin()` sanitises factoid names to `[A-Za-z0-9_-]+`, creates the target directory, and writes the file.
- `recall()` concatenates global → single workspace (if provided) → project factoids with `\n\n` separators.
- `install_instructions(path, workspace)` builds and upserts a delimited fragment in `AGENTS.md`.
- `show()` lists all factoids grouped by global, workspace, and project scopes.

The project uses `pytest`, `ruff`, and `uv`. The current version is `0.3.2` and a `CHANGELOG.md` entry is expected for the new feature.

## Proposed Solution

### Architecture overview

Introduce a small parser/normaliser for workspace strings, broaden the `location` handling in `MemoryManager`, and update the CLI and fragment helpers to operate on lists while preserving single-value call sites.

```mermaid
flowchart LR
    CLI[CLI install -w a -w b]
    Frag[AGENTS.md fragment]
    MCP_Pin[pin workspace/a,b]
    MCP_Rec[recall a,b]
    MM[MemoryManager]
    Storage[(~/.scartill/pin/workspaces/*)]

    CLI --> Frag
    MCP_Pin --> MM
    MCP_Rec --> MM
    MM --> Storage
```

### Data model and interfaces

1. **Workspace list parser & validator**
   - Function: `_parse_workspace_names(value: str | None, *, allow_empty: bool = True) -> list[str]` (or equivalent method).
   - Splits on commas, strips surrounding whitespace, and deduplicates while preserving first-seen order.
   - When `allow_empty=True` (used by `recall`), empty entries are dropped.
   - When `allow_empty=False` (used by `pin`), any empty entry or empty input raises `ValueError`.
   - Validates every retained workspace name via `_validate_workspace_name(name: str) -> str`, raising `ValueError` if it contains `/`, `\`, `..`, or is empty.

2. **`MemoryManager` changes**
   - `_get_dir(location)` validates single workspace names with `_validate_workspace_name` while preserving its existing return type.
   - Add `_get_workspace_dirs(location)` for `workspace/` locations, using `_parse_workspace_names(..., allow_empty=False)`.
   - `pin(factoid_name, factoid, location)`:
     - Validate `factoid_name` and resolve all target directories up front before creating directories or writing files.
     - If location starts with `"workspace/"`, parse and deduplicate the comma-separated suffix.
     - Write once per workspace using existing directory/file logic.
     - Return `"Factoid '<name>' pinned to '<location>' successfully."` for a single workspace, or enumerate each `'workspace/<name>'` for multiple workspaces.
   - `recall(workspace)`:
     - Parse `workspace` with `_parse_workspace_names(..., allow_empty=True)` into an ordered, deduplicated list.
     - Extend the factoid list in global → parsed workspaces → project order.

3. **CLI changes (`install`)**
   - Change the Click option signature to `multiple=True` so `-w`/`--workspace` collects a tuple.
   - Strip, validate (rejecting empty/whitespace-only values, commas, `/`, `\`, and `..`), and deduplicate collected workspace names while preserving order.
   - `install_instructions(agents_path, workspaces)` accepts `list[str]` or `None`.
   - `build_fragment(workspaces)` formats zero, one, or many workspaces into the appropriate sentence.

4. **MCP tool changes**
   - `recall` description explicitly documents comma-separated workspaces.
   - `pin` description documents `workspace/<name1>,<name2>`.
   - Parameter types remain unchanged (`str | None` for `recall`, `str` for `location`).

5. **`show` and `list_all`**
   - No functional changes.

### Key design decisions

| Decision | Rationale |
|----------|-----------|
| Repeated CLI flags (`-w a -w b`) for `install` | Matches common Unix conventions and Click's `multiple=True`. Avoids ambiguity around workspace names that may themselves contain commas. |
| Comma-separated values inside `recall`/`pin` strings | Preserves existing MCP tool signatures and existing single-value callers without requiring clients to pass arrays. |
| Single active set stored only in `AGENTS.md` | Avoids new configuration machinery; keeps the change scoped to the existing install/fragment flow. |
| `show` unchanged | Listing all workspaces already satisfies the seed's intent without complicating the CLI with active-set awareness. |

## Testing & Risk Strategy

### Critical paths to verify

1. Repeated `-w` flags produce the multi-workspace fragment.
2. Re-running `install` with a different set replaces the fragment exactly once.
3. `recall` with multiple workspaces returns the correct ordering and normalisation.
4. `pin` to multiple workspaces writes to every directory and returns an informative message.
5. Single-workspace paths are byte-for-byte backwards compatible.

### Edge and failure cases

- **Duplicate workspaces**: deduplicated while preserving order.
- **Whitespace in comma-separated values**: stripped.
- **Empty workspace entries** in `pin`/`recall`: dropped in `recall`; `ValueError` / error message in `pin` (before any writes occur).
- **Invalid or path-traversal workspace names** (`/`, `\`, `..`, or empty/comma-containing `-w` in `install`): rejected with a clear error before any filesystem changes.
- **Missing workspace directories**: silently skipped in `recall`, matching current behaviour.
- **No `-w` flag**: produces the workspace-less fragment (`PIN_INSTRUCTIONS` only), matching current behaviour.
- **Single `-w` flag**: fragment wording identical to current release.

### Test levels

| Level | Scope |
|-------|-------|
| Unit | `MemoryManager` multi-workspace `pin` and `recall`, fragment builder/parser helpers, CLI `install`. |
| Integration | Run `pin-memory install` and inspect `AGENTS.md`; run MCP-equivalent Python calls and inspect filesystem output. |
| Regression | Existing `tests/test_server.py` cases continue to pass unchanged. |

### Risks and mitigations

| Risk | Mitigation |
|------|------------|
| Changing MCP signatures breaks existing clients | Keep `recall` and `pin` parameters as single strings; add comma parsing internally. |
| Fragment replacement logic fails with plural wording | Extend `build_fragment` with explicit one-vs-many branches and reuse existing regex-based upsert. |
| Workspace name with comma or path traversal cannot be represented safely | Reject commas in `install -w` and reject `/`, `\`, and `..` in `_validate_workspace_name` across `install`, `pin`, and `recall`; document that commas are reserved as delimiters in `pin`/`recall`. |

## Task Outline

1. **Add workspace list parsing and extend `MemoryManager`**. Implement `_parse_workspace_names`, update `pin` to write to multiple workspaces, and update `recall` to consume comma-separated workspace lists with ordering/deduplication.
2. **Update `install`, fragment helpers, and CLI**. Accept multiple `-w` flags, generate plural or singular fragment text, and upsert the fragment correctly.
3. **Update MCP tool descriptions**. Document `workspace/<name1>,<name2>` for `pin` and comma-separated workspaces for `recall`.
4. **Extend unit tests**. Cover multi-workspace `pin`, `recall`, `install`, and parser helper cases while keeping existing single-workspace tests intact.
5. **Bump version and update changelog/docs**. Advance `pyproject.toml` version to `0.4.0`, add `CHANGELOG.md` entry, and update `README.md`/OpenWiki usage examples for multiple workspaces.

## Resolved Decisions

| ID | Question | Resolution |
|----|----------|------------|
| Q1 | CLI syntax for `install` | Repeated `-w/--workspace` flags using Click `multiple=True` (default-applied). |
| Q2 | `recall` multi-workspace contract | Comma-separated values inside the existing `workspace` parameter (default-applied). |
| Q3 | `pin` multi-workspace contract | Comma-separated values after `workspace/` in the existing `location` parameter (default-applied). |
| Q4 | Ordering and deduplication | Preserve supply order, keep first occurrence, emit global → parsed workspaces → project (default-applied). |
| Q5 | `show` changes | None; `show` continues to list all workspaces (default-applied). |
| Q6 | Active set persistence | Store only in `AGENTS.md` fragment (default-applied). |
| Q7 | Fragment wording | Plural inline list for multiple workspaces; singular preserved for one (default-applied). |
| Q8 | Missing workspaces | Skipped silently, matching current `recall` behaviour (default-applied). |
| Q9 | Backwards compatibility | Single-workspace paths produce identical output and messages (default-applied). |
| Q10 | Version/changelog | Bump to `0.4.0` and add `CHANGELOG.md` entry (default-applied). |
