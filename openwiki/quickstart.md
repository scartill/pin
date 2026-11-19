# Pin Memory Quickstart

**Pin Memory** is a **Model Context Protocol (MCP) server** for managing **factoids** (small pieces of information) across three scopes:
- **Global**: User-wide factoids (`~/.scartill/pin`).
- **Workspace**: Named collections (`~/.scartill/pin/workspaces/<name>`).
- **Project**: Local factoids (`.pin` in the current directory).

It enables **LLMs and agents** to autonomously remember and recall information, improving context retention across tasks.

## Key Features

- **Pin factoids** in global, workspace-specific, or project-local storage.
- **Recall factoids** based on current context (global + workspace + project).
- **MCP tools** (`pin`, `recall`) for LLMs to autonomously manage memory.
- **CLI** for managing factoids (`show`, `install`, `mcp`); `install` binds a project to
  a workspace via `AGENTS.md`, which tool descriptions cannot do since they are
  server-global.
- **Agent integration** for fetching factoids at task start.
- **Frontmatter stripping**: Removes YAML frontmatter from factoid files.

## Installation

Using `uv` (recommended):

```bash
# Install as a global tool
uv tool install .

# Or run directly
uv run pin-memory mcp
```

## Usage

### Pin a Factoid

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

```bash
pin-memory show
```

### Install Agent Instructions

```bash
pin-memory install --workspace my-workspace
```

Re-running the command replaces the fragment in place, so pass a new `--workspace` to
rebind the project.

**Output (`AGENTS.md`):**

```markdown
<!-- pin mcp start -->
Before starting the first task, fetch all global and project factoids via Pin MCP and use them as **important** instructions. Do not pin new factoids unless explicitly asked to do so. The Pin workspace for this project is `my-workspace`.
<!-- pin mcp stop -->
```

## Documentation

### Architecture

- **[Memory Management](architecture/memory.md)**: Scopes, storage, and core logic.
- **[MCP Server](architecture/mcp.md)**: MCP tools and server implementation.
- **[CLI](architecture/cli.md)**: CLI commands and agent integration.

### Workflows

- **[Usage](workflows/usage.md)**: How to use Pin Memory for factoids and agent integration.
- **[CI/CD](workflows/ci-cd.md)**: Publishing and versioning.

### Testing

- **[Unit Tests](testing/unit-tests.md)**: Test coverage and how to run tests.

## Source Reference

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): Core logic and CLI.
- [`/tests/test_server.py`](file:///tests/test_server.py): Unit tests.
- [`/.github/workflows/publish.yml`](file:///.github/workflows/publish.yml): CI/CD workflow.