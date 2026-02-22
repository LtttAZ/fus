# Research: Config Format Refactor to YAML Native Lists

**Feature**: 004-config-yaml-list
**Date**: 2026-02-22

## Decisions

### Decision 1: YAML List Format Style

**Decision**: Use inline YAML list format `[item1, item2, item3]` for columns and column-names

**Rationale**:
- Compact and readable for simple lists
- Works well with PyYAML's default output
- Easier to read than multi-line format for short lists
- Maintains consistency with existing config structure

**Alternatives considered**:
- Multi-line YAML list format: Rejected because it takes more vertical space and is less compact
- Retain comma-separated strings: Rejected per feature requirements

---

### Decision 2: Typer Multiple Option Pattern

**Decision**: Use Typer's `List[str]` with `typer.Option()` for multiple `--columns` options

**Rationale**:
- Native Typer support for multiple options using `List` type annotation
- Clean syntax: `def config(columns: List[str] = typer.Option(None, "--columns"))`
- Automatically collects multiple instances into a list
- Works with CliRunner for testing

**Alternatives considered**:
- Custom parsing of single option: Rejected - more complex, less intuitive
- Click-style multiple options: Rejected - Typer is the project's CLI framework

---

### Decision 3: Backward Compatibility Strategy

**Decision**: Config classes detect format at read time and normalize to lists

**Rationale**:
- No migration script needed
- Works transparently for users
- Old configs continue to function
- New writes use native list format

**Implementation approach**:
- In `RepoConfig.columns`, `BuildConfig.columns`, `WiqlConfig.columns` properties:
  - Check if value is already a list → return as-is
  - Check if value is a string → split by comma and return list
  - Return defaults if no value

---

### Decision 4: Test Organization Strategy

**Decision**: Move tests based on what they test:
- `tests/integration/ado/` - CLI command tests using CliRunner
- `tests/unit/ado/` - Config class tests, utility function tests

**Rationale**:
- Clear separation of concerns
- Integration tests verify end-to-end CLI behavior
- Unit tests verify individual component logic
- Aligns with pytest markers for selective test runs

**Mapping from current structure**:
| Current Location | New Location | Type |
|-----------------|--------------|------|
| `tests/ado/test_config_*.py` | `tests/integration/ado/` | Integration |
| `tests/ado/test_repo_*.py` | `tests/integration/ado/` | Integration |
| `tests/ado/test_build_*.py` | `tests/integration/ado/` | Integration |
| `tests/ado/test_workitem_*.py` | `tests/integration/ado/` | Integration |
| `tests/ado/conftest.py` | `tests/integration/ado/` | Shared fixtures |
| (new) Config class tests | `tests/unit/ado/` | Unit |

---

### Decision 5: Validation Timing

**Decision**: Validate column/column-name count match at CLI level, not config class level

**Rationale**:
- CLI has access to both values simultaneously
- Better error message context (user is setting values)
- Config class should remain flexible for reading
- Aligns with existing pattern in `ado.py`

---

## Technology References

- **Typer List Options**: https://typer.tiangolo.com/tutorial/multiple-values/multiple-options/
- **PyYAML**: https://pyyaml.org/wiki/PyYAMLDocumentation
- **pytest markers**: https://docs.pytest.org/en/stable/example/markers.html
