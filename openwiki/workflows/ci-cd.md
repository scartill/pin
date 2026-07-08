# CI/CD

Pin Memory uses **GitHub Actions** for CI/CD. The workflow automates publishing to PyPI when a new tag is pushed.

## Workflow: Publish to PyPI

**File:** [`/.github/workflows/publish.yml`](file:///.github/workflows/publish.yml)

**Triggers:**
- Push of tags matching `*.*.*` (e.g., `0.2.0`).

**Jobs:**

### `build-n-publish`

1. **Checkout**: Checks out the repository.
2. **Set up uv**: Installs `uv` and enables caching.
3. **Set up Python**: Uses the Python version from `pyproject.toml`.
4. **Build package**: Runs `uv build` to create a distribution.
5. **Publish to PyPI**: Uses `pypa/gh-action-pypi-publish` to publish the package.

**Permissions:**
- `id-token: write`: Required for trusted publishing.
- `contents: read`: Required to checkout the repository.

## Versioning

Pin Memory follows **Semantic Versioning** (`MAJOR.MINOR.PATCH`).

**Example:**

```bash
git tag -a 0.2.0 -m "Release v0.2.0"
git push origin 0.2.0
```

## Changelog

The changelog is maintained in [`/CHANGELOG.md`](file:///CHANGELOG.md) and follows the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format.

**Example Entry:**

```markdown
## [0.2.0] - 2026-07-08

### Added
- Strip YAML frontmatter from factoid files on recall.
```

## Source Reference

- [`/.github/workflows/publish.yml`](file:///.github/workflows/publish.yml): CI/CD workflow.
- [`/CHANGELOG.md`](file:///CHANGELOG.md): Changelog.

### Example

```yaml
name: Publish to PyPI

on:
  push:
    tags:
      - "*.*.*"

jobs:
  build-n-publish:
    name: Build and publish Python 🐍 distributions 📦 to PyPI
    runs-on: ubuntu-latest
    permissions:
      id-token: write
      contents: read

    steps:
      - uses: actions/checkout@v4

      - name: Set up uv
        uses: astral-sh/setup-uv@v5
        with:
          enable-cache: true

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version-file: "pyproject.toml"

      - name: Build package
        run: uv build

      - name: Publish package distributions to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
```

## Versioning

Pin Memory uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

- **Major**: Breaking changes.
- **Minor**: New features (backward-compatible).
- **Patch**: Bug fixes (backward-compatible).

## Changelog

The changelog (`/CHANGELOG.md`) follows the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format.

## Publishing a Release

1. **Update the version** in `pyproject.toml`:
   ```toml
   version = "0.2.0"
   ```

2. **Update the changelog** (`/CHANGELOG.md`):
   ```markdown
   ## [0.2.0] - 2026-07-08
   
   ### Added
   - Strip YAML frontmatter from factoid files on recall.
   ```

3. **Commit and tag the release**:
   ```bash
   git commit -m "release: v0.2.0"
   git tag 0.2.0
   git push origin 0.2.0
   ```

4. **GitHub Actions** will automatically publish the package to PyPI.

## Source Reference

- [`/.github/workflows/publish.yml`](file:///.github/workflows/publish.yml): Publish workflow.
- [`/CHANGELOG.md`](file:///CHANGELOG.md): Changelog.