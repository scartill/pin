# CLI

Pin Memory provides a CLI for managing factoids and installing agent instructions. The CLI is implemented using the `click` library (`/src/pin_memory/server.py`).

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

Installs agent instructions to `AGENTS.md`.

**Options:**
- `--workspace, -w`: Optional workspace name to include in the instructions.

**Example:**
```bash
pin-memory install --workspace my-workspace
```

**Output (`AGENTS.md`):**
```markdown
<!-- pin mcp start -->
Before starting the first task, fetch all global and project factoids via Pin MCP and use them as **important** instructions. The Pin workspace for this project is `my-workspace`.
<!-- pin mcp stop -->
```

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