# Usage

This page explains how to use Pin Memory for managing factoids and integrating with agents.

## Managing Factoids

### Pin a Factoid

Use the `pin` MCP tool to store a factoid in memory.

```json
{
  "tool": "pin",
  "factoid_name": "api_key",
  "factoid": "sk-12345",
  "location": "global"
}
```

**Response:**

```json
{
  "output": "Factoid 'api_key' pinned to 'global' successfully."
}
```

Factoids can also be written manually, as one Markdown file per factoid:

```bash
mkdir -p ~/.scartill/pin
echo "sk-12345" > ~/.scartill/pin/api_key.md
```

### Recall Factoids

Use the `recall` MCP tool to retrieve factoids from the global, workspace, and project scopes in one call.

```json
{
  "tool": "recall",
  "workspace": "my-workspace"
}
```

To recall from multiple workspaces at once, pass a comma-separated list:

```json
{
  "tool": "recall",
  "workspace": "work,personal"
}
```

**Response:**

```json
{
  "output": "sk-12345\n\nRemember to update the docs!"
}
```

YAML frontmatter is stripped from factoid files before the content is returned, so metadata such as `title:` or `tags:` never reaches the agent.

### List All Factoids

Use the `show` CLI command to list all factoids grouped by scope.

```bash
pin-memory show
```

**Example Output:**

```
Global Factoids
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Name      ┃ Content                                   ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ api_key    │ sk-12345                                  │
└────────────┴───────────────────────────────────────────┘

Workspace: my-workspace
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Name      ┃ Content                                   ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ team_note  │ Remember to update the docs!              │
└────────────┴───────────────────────────────────────────┘
```

## Scopes

| Scope      | Description                                                        | Storage Location                              |
|------------|--------------------------------------------------------------------|-----------------------------------------------|
| Global     | User-wide factoids, available across all projects and workspaces.   | `~/.scartill/pin`                             |
| Workspace  | Factoids specific to a workspace (e.g., a team or project context). | `~/.scartill/pin/workspaces/<workspace_name>` |
| Project    | Factoids local to the current project.                              | `.pin` in the current working directory       |

`recall` always reads global and project factoids, plus the workspace passed in its argument.

## Agent Integration

### Install Agent Instructions

The `install` command writes a delimited fragment into `AGENTS.md`, binding project
instructions to the Pin MCP server.

```bash
pin-memory install --workspace my-workspace
```

**Output (`AGENTS.md`):**

```markdown
<!-- pin mcp start -->
Before starting the first task, fetch all global and project factoids via Pin MCP and use them as **important** instructions. Do not pin new factoids unless explicitly asked to do so. The Pin workspace for this project is `my-workspace`.
<!-- pin mcp stop -->
```

The command is idempotent: re-running it replaces the existing fragment in place rather
than skipping, so changing `--workspace` rebinds the project, and omitting `--workspace`
removes a previously installed binding. Text outside the markers is left untouched.

Why this exists alongside the tool descriptions:

- **Timing.** Tool descriptions only inform a decision once the model already considers a
  tool relevant. The fragment tells the agent to `recall` *before* the first task, which
  no server-side description can enforce.
- **Project binding.** The workspace name is per-project configuration, while an MCP tool
  description is server-global and static.
- **Clients without MCP.** Agents that never load the server still read `AGENTS.md`.

### Fetching Factoids at Task Start

When an agent starts a task, it should:

1. Use the `recall` MCP tool to fetch factoids from global, workspace, and project scopes.
2. Use the factoids as **important instructions** for the task.

### Example Workflow

1. **Pin factoids** for the workspace:
   ```json
   {
     "tool": "pin",
     "factoid_name": "team_note",
     "factoid": "Remember to update the docs!",
     "location": "workspace/my-workspace"
   }
   ```

2. **Install agent instructions** for the workspace:
   ```bash
   pin-memory install --workspace my-workspace
   ```

3. **Agent fetches factoids** at task start:
   ```json
   {
     "tool": "recall",
     "workspace": "my-workspace"
   }
   ```

4. **Agent uses factoids** as instructions for the task.

## Source Reference

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): Core logic and CLI.