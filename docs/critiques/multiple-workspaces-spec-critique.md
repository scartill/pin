---
status: applied
target: docs/specs/multiple-workspaces.md
target-revision: 483b0bc1c0c59c06c0a424d8bbc01d948f175228
---

# Spec Critique: Multiple workspaces support

**Target:** [multiple-workspaces.md](../specs/multiple-workspaces.md)
**Mode:** Pre-split specification-level critique (`--auto`)
**Verdict:** ⚠️ **PROCEED WITH UPDATES**

## Executive Summary

The specification in `docs/specs/multiple-workspaces.md` translates the seed intent (`docs/seed/multiple-workspaces.md`) into a concise, backwards-compatible design that preserves existing MCP tool signatures and `AGENTS.md` persistence. However, four **Must-Address** defects block implementation:

1. An internal contradiction in the proposed `_parse_workspace_names` helper, which claims both to drop empty entries and to raise `ValueError` on empty entries.
2. Missing path-traversal and character validation for workspace names, coupled with an inaccurate claim in the risk table about existing filename sanitisation.
3. Unspecified deduplication, pre-write validation atomicity, and multi-workspace success message format for `pin`.
4. Ambiguous `install` CLI edge cases (duplicate `-w` flags, empty/whitespace `-w` values, comma-containing `-w` values, and an inaccurate description of the no-`-w` case).

All four issues are straightforward to resolve in the specification without changing the overall architecture. One stakeholder question regarding `pin-memory show` (deferred via default-applied Q5) and three non-blocking recommendations are preserved below for human review.

---

## Product Lens Findings

### 1a. Problem Validation
- No blocking gaps. The problem statement accurately reflects the single-workspace limitation in `src/pin_memory/server.py` and keeps scope bounded.

### 1b. User Value Assessment
- **P3 (🤔 Question — `show` divergence from seed):** `docs/seed/multiple-workspaces.md` states that `pin-memory show` should continue to list every workspace "but groups the active ones clearly". The spec leaves `show` unchanged per default-applied Q5 (`docs/plans/multiple-workspaces.questions.md`). Because Q5 was resolved by default rather than explicit stakeholder confirmation, confirm whether deferring active-workspace grouping in `show` is acceptable for `0.4.0`.
  - *Suggestion:* Confirm with the stakeholder before `Split Tasks` or release, or keep `show` grouping as a documented follow-up.

### 1c. Alternative Approaches
- No blocking gaps. Keeping `recall` and `pin` parameters as strings avoids breaking existing MCP clients.

### 1d. Edge Cases & User Experience
- **P1 (🎯 Must-Address — `install` CLI edge cases and inaccurate no-`-w` description):**
  1. Requirement 1 does not define behaviour for duplicate `-w` flags (`pin-memory install -w alpha -w alpha`) or empty/whitespace-only `-w` values (`-w ""` or `-w "  "`).
  2. Requirement 1 states comma-separated values in a single `-w` flag are not supported, yet if a user passes `-w "alpha,beta"`, `install` would write `` `alpha,beta` `` into `AGENTS.md`, which `recall("alpha,beta")` would then split into `alpha` and `beta`.
  3. Edge and failure cases (line 150) inaccurately states "No `-w` flag: unchanged single-workspace fragment (or no fragment text if no workspace)"; passing no `-w` produces the workspace-less `PIN_INSTRUCTIONS` fragment.
  - *Suggestion:* Specify that `install` strips and deduplicates `-w` values (preserving first-seen order), rejects empty/whitespace-only or comma/separator-containing `-w` values with a clear CLI error, and state accurately that no `-w` flag produces the workspace-less fragment.
- **P2 (💡 Recommendation — Agent guidance in `AGENTS.md` fragment):**
  The plural fragment `"The Pin workspaces for this project are \`alpha\`, \`beta\`."` relies on the LLM reading `recall`'s tool description to know that workspaces should be passed comma-separated.
  - *Suggestion:* Consider adding a brief parenthetical or example in the fragment or `PIN_INSTRUCTIONS` (e.g., passing them comma-separated to `recall`) if agent compliance testing shows ambiguity.

### 1e. Success Measurement
- No blocking gaps for a small CLI/MCP utility; acceptance criteria are concrete and verifiable.

---

## Engineering Lens Findings

### 2a. Architecture Soundness
- **E1 (🎯 Must-Address — Contradictory `_parse_workspace_names` specification):**
  In `Proposed Solution > Data model and interfaces`, item 1 states that `_parse_workspace_names` both "drops empty strings" and "Raises `ValueError` if any entry would resolve to an empty name". These behaviours are mutually exclusive in an unparameterised function: `recall` requires empty segments to be dropped (Requirement 2), whereas `pin` requires any empty segment to raise an error (Requirement 3).
  - *Suggestion:* Parameterise the parser (e.g. `_parse_workspace_names(value: str | None, *, allow_empty: bool = True) -> list[str]`) so `recall` calls it with `allow_empty=True` (dropping empty entries) and `pin` calls it with `allow_empty=False` (raising `ValueError` on any empty segment or empty suffix).

### 2b. Failure Mode Analysis
- **E3 (🎯 Must-Address — `pin` multi-workspace deduplication, atomicity, and return format):**
  Requirement 3 does not specify: (a) whether duplicate workspace names in `"workspace/alpha,alpha"` are deduplicated before writing, (b) whether validation happens before any filesystem writes (so `"workspace/alpha,"` does not write to `alpha` before failing on the trailing empty entry), and (c) the exact success message format for multi-workspace `pin` vs single-workspace backwards compatibility.
  - *Suggestion:* Specify that `pin` deduplicates workspace names preserving first-seen order, validates `factoid_name` and all workspace names before creating directories or writing files, preserves `"Factoid '<name>' pinned to '<location>' successfully."` for single-workspace calls, and defines the multi-workspace success message format.
- **E4 (💡 Recommendation — Partial `OSError` reporting in multi-workspace `pin`):**
  If writing fails on the second workspace after the first succeeds (e.g., permission error), a generic single error message hides that the first write succeeded.
  - *Suggestion:* Record per-workspace write outcomes and report both succeeded and failed workspaces if an `OSError` occurs mid-loop.

### 2c. Security & Privacy Review
- **E2 (🎯 Must-Address — Missing workspace name and path-traversal validation):**
  In `src/pin_memory/server.py`, `_get_dir` and `recall` join `self.workspaces_root / workspace_name` without validating `workspace_name`. Values such as `..`, `../other`, `/etc`, or `a/b` can escape `self.workspaces_root`. Furthermore, the Risks and mitigations table claims "workspace names with commas are already discouraged by the existing simple name sanitisation used for filenames", which is incorrect: `server.py` only sanitises `factoid_name`, not `workspace_name`.
  - *Suggestion:* Require explicit workspace name validation across `pin`, `recall`, and `install` (rejecting empty names, path separators `/`, `\`, `..` segments, and commas in individual names), and correct the inaccurate statement in Risks and mitigations.

### 2d. Performance & Scalability
- No blocking gaps. Workspace counts per project are small and filesystem reads/writes are local.

### 2e. Testing Strategy
- **E5 (💡 Recommendation — Expanded test cases for validation and documentation checks):**
  - *Suggestion:* Ensure the Testing & Risk Strategy explicitly covers path-traversal rejection (`..`, `/`, `\`), pre-write validation atomicity on invalid multi-workspace `pin` inputs, and verification of `CHANGELOG.md` / `README.md` updates.

### 2f. Operational Readiness
- No blocking gaps; `pyproject.toml` version bump (`0.3.2` → `0.4.0`) and `CHANGELOG.md` entry are included in the Task Outline.

### 2g. Dependencies & Integration Risks
- No blocking gaps; existing Click, FastMCP, and Rich dependencies are unchanged.

---

## Cross-Lens Insights

- **X1 (Product × Engineering — `install -w` and `recall` input contract alignment):** Rejecting commas, path separators, and empty/whitespace-only names in `install -w` (P1) and validating workspace names in `pin`/`recall` (E2) eliminates both a silent UX mismatch (`install -w "a,b"` vs `recall("a,b")`) and path-traversal risk using one shared validation rule.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| E1 | Engineering | 🎯 | Architecture Soundness | `_parse_workspace_names` contradicts itself by both dropping empty strings and raising `ValueError` on empty entries | Parameterise with `allow_empty: bool = True` (`True` for `recall`, `False` for `pin`) |
| E2 | Engineering | 🎯 | Security & Privacy | Workspace names lack path-traversal validation; risk table falsely claims workspace names are already sanitised | Validate workspace names (reject `/`, `\`, `..`, empty, commas) and fix risk table |
| E3 | Engineering | 🎯 | Failure Modes | `pin` lacks deduplication, pre-write validation atomicity, and multi-workspace return message format | Deduplicate preserving order, validate all inputs before writing, and define return message |
| P1 / X1 | Both | 🎯 | Edge Cases & UX | `install` omits duplicate, empty/whitespace, and comma-containing `-w` behaviour; no-`-w` edge case is misdescribed | Strip/deduplicate `-w`, reject empty or comma/separator values, fix no-`-w` wording |
| P2 | Product | 💡 | Edge Cases & UX | Plural `AGENTS.md` fragment relies on `recall` docstring for comma-separated invocation | Consider adding a brief usage hint in `AGENTS.md` fragment if needed |
| E4 | Engineering | 💡 | Failure Modes | Mid-loop `OSError` in multi-workspace `pin` could hide partial writes | Report both succeeded and failed workspaces on `OSError` |
| E5 | Engineering | 💡 | Testing Strategy | Testing strategy lacks explicit path-traversal and atomicity cases | Add path-traversal, pre-write atomicity, and doc-check coverage |
| P3 | Product | 🤔 | User Value | `show` left unchanged via default-applied Q5 despite seed requesting active-workspace grouping | Confirm with stakeholder that deferring `show` grouping is acceptable for `0.4.0` |
