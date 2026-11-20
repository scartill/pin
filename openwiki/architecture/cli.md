# CLI

Pin Memory provides a CLI for managing factoids and installing agent instructions. The CLI is implemented using the `click` library (`/src/pin_memory/server.py`).

## Global Options

### `--version`

Prints the installed `pin-memory` version and exits.

**Example:**
```bash
pin-memory --version
pin-memory, version 0.3.1
```

## Commands

### `pin-memory show`

Lists all factoids grouped by scope (global, workspaces, and local).

**Example Output:**
```
Global Factoids
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Name      ┃ Content                                   ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ api_key    │ sk-12345                                  │
└────────────┴───────────────────────────────────────────┘

Workspace: my-workspace
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Name      ┃ Content                                   ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ team_note  │ Remember to update the docs!              │
└────────────┴───────────────────────────────────────────┘
```

### `pin-memory install`

Installs agent instructions to `AGENTS.md`. The fragment is delimited by
`<!-- pin mcp start -->` and `<!-- pin mcp stop -->`.

**Options:**
- `--workspace, -w`: Optional workspace name to include in the instructions. Can be
  repeated to bind a project to multiple workspaces.

**Examples:**
```bash
pin-memory install --workspace my-workspace
pin-memory install --workspace work --workspace personal
```

**Output (`AGENTS.md`, single workspace):**
```markdown
<!-- pin mcp start -->
Before starting the first task, fetch all global and project factoids via Pin MCP and use them as **important** instructions. Do not pin new factoids unless explicitly asked to do so. The Pin workspace for this project is `my-workspace`.
<!-- pin mcp stop -->
```

**Output (`AGENTS.md`, multiple workspaces):**
```markdown
<!-- pin mcp start -->
Before starting the first task, fetch all global and project factoids via Pin MCP and use them as **important** instructions. Do not pin new factoids unless explicitly asked to do so. The Pin workspaces for this project are `work`, `personal`.
<!-- pin mcp stop -->
```

Re-running the command replaces the existing fragment instead of skipping, so changing
`--workspace` rebinds the project and omitting it removes a stale binding. Text outside
the markers is preserved.

### `pin-memory mcp`

Launches the MCP server (stdio).

**Example:**
```bash
pin-memory mcp
```

## Entry Point

The CLI is defined in `/src/pin_memory/server.py` and exposed via `pyproject.toml`:

```toml
[project.scripts]
pin-memory = "pin_memory.main:main"
```

## Source Reference

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): CLI implementation.