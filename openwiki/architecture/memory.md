# Memory Management

Pin Memory manages factoids across three scopes:
- **Global**: User-wide factoids (`~/.scartill/pin`).
- **Workspace**: Named collections (`~/.scartill/pin/workspaces/<name>`).
- **Project**: Local factoids (`.pin` in the current directory).

## Core Logic

The `MemoryManager` class (`/src/pin_memory/server.py`) handles:
- **Pinning**: Storing factoids in the specified scope.
- **Recalling**: Retrieving factoids from global, workspace, and project scopes.
- **Listing**: Displaying all factoids grouped by scope.

### Key Methods

#### `pin(factoid_name: str, factoid: str, location: str) -> str`

Stores a factoid in the specified location.

**Location Options:**
- `global`: User-wide storage.
- `workspace/<name>`: Named workspace storage.
- `project`: Local project storage.

**Example:**
```python
manager.pin("api_key", "sk-12345", "global")
```

#### `recall(workspace: str | None = None) -> str`

Recalls factoids from global, optional workspace, and project scopes.

**Example:**
```python
manager.recall("my-workspace")
```

#### `list_all() -> dict`

Lists all factoids grouped by location.

**Example Output:**
```json
{
  "global": [{"name": "api_key", "content": "sk-12345"}],
  "workspaces": {
    "my-workspace": [{"name": "team_note", "content": "Update docs!"}]
  },
  "local": []
}
```

## Storage

Factoids are stored as **Markdown files** (`.md`) in the respective directories. The filename is derived from the `factoid_name` (sanitized for filesystem safety).

**Example:**
- Factoid: `api_key`
- File: `~/.scartill/pin/api_key.md`
- Content: `sk-12345`

## Frontmatter Stripping

Pin Memory strips **YAML frontmatter** from factoid files on recall. This ensures only the core content is returned.

**Example:**

**Input (`api_key.md`):**
```markdown
---
title: API Key
---
sk-12345
```

**Output:**
```
sk-12345
```

## Source Reference

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): `MemoryManager` class.

## MemoryManager

The `MemoryManager` class (`/src/pin_memory/server.py`) handles all memory operations:

### Key Methods

- **`pin(factoid_name, factoid, location)`**: Stores a factoid in the specified scope.
  - `factoid_name`: Name of the factoid (used as the filename).
  - `factoid`: Content of the factoid (stored as Markdown).
  - `location`: Scope (`"global"`, `"project"`, or `"workspace/<name>"`).

- **`recall(workspace)`**: Retrieves factoids from global, workspace (if provided), and project scopes.
  - Returns a concatenated string of all factoids.

- **`list_all()`**: Lists all factoids grouped by scope (for the CLI `show` command).

### Factoid Storage

- Factoids are stored as `.md` files in the target directory.
- Filenames are sanitized to ensure filesystem safety.
- Content is stripped of YAML frontmatter (e.g., `---
title: ...
---
`) on recall.

### Example

```python
from pin_memory.server import MemoryManager

manager = MemoryManager()

# Pin a factoid to the global scope
manager.pin("api_key", "sk-12345", "global")

# Recall factoids from global and project scopes
factoids = manager.recall()
```

## Source Reference

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): `MemoryManager` class and core logic.