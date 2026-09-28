# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2026-09-28

### Fixed
- Pin `mcp[cli]` to `>=1.0,<2`. Unpinned dependency caused global installs
  (`uv tool install`) to resolve mcp 2.x, which renamed `FastMCP` and broke
  imports at runtime. `uv run` was unaffected because it used the pinned
  version from `uv.lock`.

## [0.2.0] - 2026-07-08

### Added
- Strip YAML frontmatter from factoid files on recall.

## [0.1.0] - 2026-05-02

### Added
- Initial release of Pin Memory MCP server.
- Support for global, workspace, and project scopes.
- CLI for managing factoids and installing agent instructions.
- GitHub Actions workflow for PyPI publishing.
- Standard project metadata and documentation.
