# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.0] - 2026-11-20

### Added
- Multiple workspace support: bind a project to several workspaces at once with
  `pin-memory install -w <workspace1> -w <workspace2>`.
- `recall` now accepts comma-separated workspace names (e.g. `"team-a,team-b"`).
- `pin` can write the same factoid to multiple workspaces via
  `"workspace/<name1>,<name2>"`.

### Changed
- `--workspace / -w` on `install` now accepts repeated flags; values are validated,
  stripped, deduplicated, and ordered by first appearance.
- Workspace names are now validated consistently across `pin`, `recall`, and
  `install` (alphanumeric, dashes, and underscores only).

## [0.3.2] - 2026-11-19

### Changed
- `install` now replaces an existing Pin fragment in place instead of skipping, so
  re-running with a different `--workspace` rebinds the project, and omitting
  `--workspace` clears a stale binding. Surrounding `AGENTS.md` content is preserved.
- Behavioural constraints (`recall` before the first task, `pin` only when explicitly
  asked) are now also in the MCP tool descriptions, where the model sees them at the
  point of use, not only in the installed `AGENTS.md` fragment.

### Added
- `--version` CLI option that reports the installed `pin-memory` version.
- Unit tests for `install`/`AGENTS.md` fragment generation and updating.

### Fixed
- Deduplicated the repeated sections in `openwiki/workflows/usage.md`.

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
