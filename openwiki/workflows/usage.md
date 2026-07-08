# Usage

This page explains how to use Pin Memory for managing factoids and integrating with agents.

## Managing Factoids

### Pin a Factoid

Use the `pin` MCP tool or CLI to store a factoid in memory.

#### MCP Request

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

#### CLI Equivalent

```bash
pin-memory mcp
```

Then send the MCP request above.

### Recall Factoids

Use the `recall` MCP tool to retrieve factoids from global, workspace, and project scopes.

#### MCP Request

```json
{
  "tool": "recall",
  "workspace": "my-workspace"
}
```

**Response:**

```json
{
  "output": "sk-12345\n\nRemember to update the docs!"
}
```

#### CLI Equivalent

```bash
pin-memory show
```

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

## Agent Integration

### Install Agent Instructions

Use the `install` CLI command to add a fragment to `AGENTS.md` that instructs agents to fetch factoids at the start of tasks.

```bash
pin-memory install --workspace my-workspace
```

**Output (`AGENTS.md`):**

```markdown
<!-- pin mcp start -->
Before starting the first task, fetch all global and project factoids via Pin MCP and use them as **important** instructions. The Pin workspace for this project is `my-workspace`.
<!-- pin mcp stop -->
```

### Fetching Factoids at Task Start

When an agent starts a task, it should:
1. Use the `recall` MCP tool to fetch factoids from global, workspace, and project scopes.
2. Use the factoids as **important instructions** for the task.

**Example MCP Request:**

```json
{
  "tool": "recall",
  "workspace": "my-workspace"
}
```

## Scopes

| Scope      | Description                                                                 | Storage Location                                  |
|------------|-----------------------------------------------------------------------------|---------------------------------------------------|
| Global     | User-wide factoids, available across all projects and workspaces.          | `~/.scartill/pin`                                 |
| Workspace  | Factoids specific to a workspace (e.g., a team or project context).        | `~/.scartill/pin/workspaces/<workspace_name>`     |
| Project    | Factoids local to the current project.                                     | `.pin` in the current working directory            |

## Source Reference

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): Core logic and CLI.

## Managing Factoids

### Pin a Factoid

Use the `pin` MCP tool to store a factoid in memory.

**Example:**

```bash
pin-memory mcp
```

**MCP Request:**
```json
{
  "tool": "pin",
  "factoid_name": "api_key",
  "factoid": "sk-12345",
  "location": "global"
}
```

### Recall Factoids

Use the `recall` MCP tool to retrieve factoids.

**Example:**

```json
{
  "tool": "recall",
  "workspace": "my-workspace"
}
```

**Response:**
```json
{
  "output": "sk-12345\n\nRemember to update the docs!"
}
```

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

## Agent Integration

### Install Agent Instructions

Use the `install` CLI command to add Pin Memory instructions to `AGENTS.md`.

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

### Fetching Factoids at Task Start

When an agent starts a task, it should:
1. Use the `recall` MCP tool to fetch factoids from global, workspace, and project scopes.
2. Use the factoids as **important instructions** for the task.

**Example Workflow:**

```python
# Agent fetches factoids at task start
factoids = recall("my-workspace")
# factoids = "sk-12345\n\nRemember to update the docs!"
```

## Source Reference

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): CLI and MCP tools.

## Managing Factoids

### Pin a Factoid

Use the MCP `pin` tool or manually create a Markdown file in the target scope:

```bash
# Using MCP
{
  "tool": "pin",
  "factoid_name": "api_key",
  "factoid": "sk-12345",
  "location": "global"
}
```

**Manual:**
```bash
mkdir -p ~/.scartill/pin
echo "sk-12345" > ~/.scartill/pin/api_key.md
```

### Recall Factoids

Use the MCP `recall` tool or the CLI `show` command:

```bash
# Using MCP
{
  "tool": "recall",
  "workspace": "my-workspace"
}
```

**CLI:**
```bash
pin-memory show
```

### Scopes

| Scope      | Example Location                          | Use Case                                  |
|------------|-------------------------------------------|-------------------------------------------|
| Global     | `~/.scartill/pin/api_key.md`              | User-wide preferences or secrets.         |
| Workspace  | `~/.scartill/pin/workspaces/dev/api.md`   | Team or project-specific instructions.    |
| Project    | `.pin/local_note.md`                      | Project-local context.                    |

## Agent Integration

### Install Agent Instructions

Run the following command to install agent instructions to `AGENTS.md`:

```bash
pin-memory install --workspace my-workspace
```

This adds a fragment to `AGENTS.md`:

```markdown
<!-- pin mcp start -->
Before starting the first task, fetch all global and project factoids via Pin MCP and use them as **important** instructions. The Pin workspace for this project is `my-workspace`.
<!-- pin mcp stop -->
```

### Fetch Factoids at Task Start

Agents should use the `recall` tool at the start of tasks to fetch factoids:

```json
{
  "tool": "recall",
  "workspace": "my-workspace"
}
```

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

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): Memory management and MCP tools.