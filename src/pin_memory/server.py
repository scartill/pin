from importlib import metadata
from pathlib import Path
from typing import Literal

import re

import click
from mcp.server.fastmcp import FastMCP
from rich.console import Console
from rich.table import Table


try:
    __version__ = metadata.version("pin-memory")
except metadata.PackageNotFoundError:
    __version__ = "unknown"


class MemoryManager:
    """Manages factoids stored in various scopes."""

    def __init__(self):
        self.global_dir = Path.home() / ".scartill" / "pin"
        self.workspaces_root = self.global_dir / "workspaces"
        self.project_dir = Path(".pin")

    def _get_dir(self, location: str) -> Path:
        """Resolve the directory for a given location string."""
        if location == "global":
            return self.global_dir
        if location == "project":
            return self.project_dir
        if location.startswith("workspace/"):
            workspace_name = location.split("/", 1)[1]
            if not workspace_name:
                raise ValueError("Workspace name cannot be empty")
            return self.workspaces_root / workspace_name
        raise ValueError(f"Invalid location: {location}")

    def pin(self, factoid_name: str, factoid: str, location: str = "global") -> str:
        """Store a factoid in memory at the specified location."""
        try:
            target_dir = self._get_dir(location)
        except ValueError as e:
            return f"Error: {e}"

        # Ensure name is safe for filesystem
        safe_name = "".join(
            c for c in factoid_name if c.isalnum() or c in ("-", "_")
        ).strip()
        if not safe_name:
            return (
                "Error: factoid_name must contain alphanumeric, dashes, or underscores."
            )

        target_dir.mkdir(parents=True, exist_ok=True)
        file_path = target_dir / f"{safe_name}.md"
        try:
            file_path.write_text(factoid, encoding="utf-8")
            return f"Factoid '{factoid_name}' pinned to '{location}' successfully."
        except Exception as e:
            return f"Error writing factoid: {e}"

    def _read_factoids(self, target_dir: Path) -> list[str]:
        """Read all factoids from a specific directory."""
        return [f["content"] for f in self._get_factoids(target_dir)]

    @staticmethod
    def _strip_frontmatter(text: str) -> str:
        """Remove YAML frontmatter (--- delimited block at start of text)."""
        return re.sub(
            r"\A---\s*\n(.*?\n)?---\s*\n?", "", text, count=1, flags=re.DOTALL
        )

    def _get_factoids(self, target_dir: Path) -> list[dict]:
        """Get all factoids from a specific directory as list of dicts {name, content}."""
        results = []
        if target_dir.exists() and target_dir.is_dir():
            for file in sorted(target_dir.glob("*.md")):
                content = None
                # Try common encodings
                for enc in ["utf-8-sig", "utf-16", "latin-1"]:
                    try:
                        content = file.read_text(encoding=enc).strip()
                        break
                    except (UnicodeDecodeError, Exception):
                        continue

                if content is not None:
                    content = self._strip_frontmatter(content).strip()
                    results.append({"name": file.stem, "content": content})
                else:
                    # If we really can't read it, add a placeholder so user knows something is there
                    results.append(
                        {
                            "name": file.stem,
                            "content": "[ERROR: Could not decode file content]",
                        }
                    )
        return results

    def recall(self, workspace: str | None = None) -> str:
        """Recall pinned factoids from global, optional workspace, and local project scopes."""
        all_factoids: list[str] = []

        # 1. Global factoids - always
        all_factoids.extend(self._read_factoids(self.global_dir))

        # 2. Workspace factoids - if workspace is provided
        if workspace:
            workspace_dir = self.workspaces_root / workspace
            all_factoids.extend(self._read_factoids(workspace_dir))

        # 3. Project factoids - if present
        all_factoids.extend(self._read_factoids(self.project_dir))

        if not all_factoids:
            return "No factoids found in memory."

        return "\n\n".join(all_factoids)

    def list_all(self) -> dict:
        """List all factoids grouped by location."""
        results = {
            "global": self._get_factoids(self.global_dir),
            "workspaces": {},
            "local": self._get_factoids(self.project_dir),
        }

        if self.workspaces_root.exists() and self.workspaces_root.is_dir():
            for workspace_dir in sorted(self.workspaces_root.iterdir()):
                if workspace_dir.is_dir():
                    workspace_factoids = self._get_factoids(workspace_dir)
                    if workspace_factoids:
                        results["workspaces"][workspace_dir.name] = workspace_factoids

        return results


PIN_START_MARKER = "<!-- pin mcp start -->"
PIN_STOP_MARKER = "<!-- pin mcp stop -->"

PIN_INSTRUCTIONS = (
    "Before starting the first task, fetch all global and project factoids via Pin MCP "
    "and use them as **important** instructions. Do not pin new factoids unless "
    "explicitly asked to do so."
)


def build_fragment(workspace: str | None = None) -> str:
    """Build the agent instructions fragment, optionally binding a workspace."""
    instruction = PIN_INSTRUCTIONS
    if workspace:
        instruction += f" The Pin workspace for this project is `{workspace}`."
    return f"{PIN_START_MARKER}\n{instruction}\n{PIN_STOP_MARKER}\n"


def upsert_fragment(content: str, fragment: str) -> str:
    """Replace an existing Pin fragment in place, or append a new one."""
    pattern = re.compile(
        re.escape(PIN_START_MARKER) + r".*?" + re.escape(PIN_STOP_MARKER) + r"\n?",
        re.DOTALL,
    )
    if pattern.search(content):
        return pattern.sub(lambda _: fragment, content, count=1)

    separator = ""
    if content and not content.endswith("\n"):
        separator = "\n"
    return f"{content}{separator}\n{fragment}"


def install_instructions(
    agents_path: Path, workspace: str | None = None
) -> tuple[bool, str]:
    """Create or update the Pin fragment in an agent instructions file.

    Returns a (changed, message) tuple.
    """
    fragment = build_fragment(workspace)
    name = agents_path.name

    if agents_path.exists():
        content = agents_path.read_text(encoding="utf-8")
        updated = upsert_fragment(content, fragment)
        if updated == content:
            return False, f"{name} already contains the current Pin MCP fragment."
        try:
            agents_path.write_text(updated, encoding="utf-8")
        except OSError as e:
            return False, f"Error updating {name}: {e}"
        action = "Updated" if PIN_START_MARKER in content else "Added"
        return True, f"{action} Pin MCP fragment in {name}."

    try:
        agents_path.write_text(fragment, encoding="utf-8")
    except OSError as e:
        return False, f"Error creating {name}: {e}"
    return True, f"Created {name} with Pin MCP fragment."


@click.group()
@click.version_option(version=__version__, prog_name="pin-memory")
def cli():
    """Pin MCP – Memory management across global, workspace, and project scopes."""
    pass


@cli.command("show")
def show():
    """List all factoids grouped by location (global, workspaces, and local)."""
    manager = MemoryManager()
    all_factoids = manager.list_all()
    console = Console()

    def print_section(title: str, factoids: list[dict]):
        if not factoids:
            return
        table = Table(
            title=title, show_header=True, header_style="bold magenta", box=None
        )
        table.add_column("Name", style="cyan", no_wrap=True)
        table.add_column("Content", style="green")
        for f in factoids:
            table.add_row(f["name"], f["content"])
        console.print(table)
        console.print()

    # 1. Global
    print_section("Global Factoids", all_factoids["global"])

    # 2. Workspaces
    for ws_name, ws_factoids in sorted(all_factoids["workspaces"].items()):
        print_section(f"Workspace: {ws_name}", ws_factoids)

    # 3. Local
    print_section("Local Project Factoids", all_factoids["local"])

    if (
        not all_factoids["global"]
        and not all_factoids["workspaces"]
        and not all_factoids["local"]
    ):
        console.print("[yellow]No factoids found in memory.[/yellow]")


@cli.command("install")
@click.option(
    "--workspace", "-w", help="Optional workspace name to include in the instructions."
)
def install(workspace: str | None) -> None:
    """Add or update the agent instructions fragment in AGENTS.md.

    Re-running updates the existing fragment in place, so changing
    --workspace rebinds the project instead of being ignored.
    """
    changed, message = install_instructions(Path("AGENTS.md"), workspace)
    console = Console()
    if changed:
        console.print(f"[green]{message}[/green]")
    elif message.startswith("Error"):
        console.print(f"[red]{message}[/red]")
    else:
        console.print(f"[yellow]{message}[/yellow]")


@cli.command("mcp")
def mcp_cmd():
    """Launch the Pin MCP server (stdio)."""
    mcp = FastMCP("Pin")
    manager = MemoryManager()

    @mcp.tool()
    def pin(
        factoid_name: str, factoid: str, location: Literal["global", "project"] | str
    ) -> str:
        """Store a factoid in memory.

        Only pin when explicitly asked to do so; never pin unprompted, and never pin
        credentials or secrets unless the user names the factoid themselves.

        If asked to pin to a workspace, use "workspace/<name>" for location. Example: "workspace/my-workspace".

        If asked to pin locally or for the current projects, use "project" for location.

        Args:
            factoid_name: The name of the factoid.
            factoid: The fact content.
            location: Where to store it ("global", "workspace/<name>", or "project").
        """
        return manager.pin(factoid_name, factoid, location)

    @mcp.tool()
    def recall(workspace: str | None = None) -> str:
        """Recall pinned factoids.

        Call this before starting the first task in a session, and use the result as
        important instructions for the rest of the work.

        Returns global, requested workspace, and local project factoids.

        Args:
            workspace: Optional name of the workspace to include.
        """
        return manager.recall(workspace)

    mcp.run()


def main():
    cli()
