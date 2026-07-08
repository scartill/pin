# MCP Server

Pin Memory exposes two **MCP tools** for LLMs to autonomously manage factoids:
- **`pin`**: Store a factoid in memory.
- **`recall`**: Retrieve factoids from memory.

The MCP server is implemented using the `FastMCP` framework (`/src/pin_memory/server.py`).

## Tools

### `pin(factoid_name: str, factoid: str, location: str) -> str`

Stores a factoid in memory.

**Parameters:**
- `factoid_name`: Name of the factoid (e.g., `api_key`).
- `factoid`: Content of the factoid (e.g., `sk-12345`).
- `location`: Where to store the factoid (`global`, `workspace/<name>`, or `project`).

**Example Request:**
```json
{
  "tool": "pin",
  "factoid_name": "api_key",
  "factoid": "sk-12345",
  "location": "global"
}
```

**Example Response:**
```json
{
  "output": "Factoid 'api_key' pinned to 'global' successfully."
}
```

### `recall(workspace: str | None = None) -> str`

Recalls factoids from global, optional workspace, and project scopes.

**Parameters:**
- `workspace`: Optional name of the workspace to include.

**Example Request:**
```json
{
  "tool": "recall",
  "workspace": "my-workspace"
}
```

**Example Response:**
```json
{
  "output": "sk-12345\n\nRemember to update the docs!"
}
```

## Server Implementation

The MCP server is launched via the `pin-memory mcp` CLI command. It:
- Initializes `FastMCP` with the name `Pin`.
- Registers the `pin` and `recall` tools.
- Runs as a stdio server.

**Source Reference:**
- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): MCP server implementation.

### `recall(workspace)`

Recalls factoids from global, workspace (if provided), and project scopes.

**Parameters:**
- `workspace`: Optional name of the workspace (string).

**Example:**
```json
{
  "tool": "recall",
  "workspace": "my-workspace"
}
```

**Response:**
```
"Factoid 1 content\n\nFactoid 2 content"
```

## Server Implementation

The MCP server is implemented using the `FastMCP` framework (`/src/pin_memory/server.py`).

### Key Components

- **`mcp_cmd()`**: CLI command to launch the MCP server (`pin-memory mcp`).
- **`@mcp.tool()`**: Decorator to register MCP tools.
- **`FastMCP`**: MCP server framework for stdio communication.

### Example

```python
from mcp.server.fastmcp import FastMCP
from pin_memory.server import MemoryManager

mcp = FastMCP("Pin")
manager = MemoryManager()

@mcp.tool()
def pin(factoid_name: str, factoid: str, location: str) -> str:
    return manager.pin(factoid_name, factoid, location)

@mcp.tool()
def recall(workspace: str | None = None) -> str:
    return manager.recall(workspace)

mcp.run()
```

## MCP Configuration

To use Pin Memory with an MCP client, add it to your client's configuration:

```json
{
  "mcpServers": {
    "pin-memory": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/pin-memory",
        "run",
        "pin-memory",
        "mcp"
      ]
    }
  }
}
```

## Source Reference

- [`/src/pin_memory/server.py`](file:///src/pin_memory/server.py): MCP server implementation.