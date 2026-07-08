# Unit Tests

Pin Memory includes unit tests for core functionality, including memory management and frontmatter stripping. The tests are implemented using `pytest` and located in [`/tests/test_server.py`](file:///tests/test_server.py).

## Test Coverage

### Memory Management

#### `test_read_factoids_behavior`

Verifies that `_read_factoids` returns stripped content via `_get_factoids`.

#### `test_get_factoids_behavior`

Verifies that `_get_factoids` strips content and handles names.

#### `test_recall_uses_read_factoids`

Verifies that `recall` includes factoids from global and project scopes.

### Frontmatter Stripping

#### `test_strip_frontmatter_removes_yaml_block`

Verifies that `_strip_frontmatter` removes YAML frontmatter from content.

**Example:**

```python
text = """---
title: Test
date: 2024-01-01
---
Actual content here."""
result = MemoryManager._strip_frontmatter(text)
assert result == "Actual content here."
```

#### `test_strip_frontmatter_no_frontmatter`

Verifies that `_strip_frontmatter` leaves content without frontmatter unchanged.

#### `test_strip_frontmatter_only_strips_at_start`

Verifies that `---` in the middle of content is not treated as frontmatter.

#### `test_strip_frontmatter_empty_frontmatter`

Verifies that empty frontmatter blocks are stripped.

#### `test_get_factoids_strips_frontmatter`

Verifies that `_get_factoids` strips YAML frontmatter from file content.

## Running Tests

Use `uv` to run the test suite:

```bash
uv run pytest
```

## Source Reference

- [`/tests/test_server.py`](file:///tests/test_server.py): Unit tests.

## Running Tests

Use `uv` to run the test suite:

```bash
uv run pytest
```

## Test Structure

- **`setUp`**: Creates a temporary directory for each test and overrides `MemoryManager` paths.
- **`tearDown`**: Removes the temporary directory after each test.

### Example

```python
import unittest
from pathlib import Path
import shutil
import tempfile
from pin_memory.server import MemoryManager

class TestMemoryManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp())
        self.manager = MemoryManager()
        # Override directories to use our temp dir
        self.manager.global_dir = self.test_dir / "global"
        self.manager.workspaces_root = self.test_dir / "workspaces"
        self.manager.project_dir = self.test_dir / "project"

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_recall_uses_read_factoids(self):
        """Verify recall includes all factoids from global and project."""
        self.manager.global_dir.mkdir(parents=True)
        self.manager.project_dir.mkdir(parents=True)

        (self.manager.global_dir / "g1.md").write_text("global fact", encoding="utf-8")
        (self.manager.project_dir / "p1.md").write_text(
            "project fact", encoding="utf-8"
        )

        output = self.manager.recall()
        self.assertIn("global fact", output)
        self.assertIn("project fact", output)
        self.assertEqual(output, "global fact\n\nproject fact")
```

## Source Reference

- [`/tests/test_server.py`](file:///tests/test_server.py): Unit tests.