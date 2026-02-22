# Research: Config Files in Home Directory

**Feature**: 005-config-home-dir
**Date**: 2026-02-22

## Decisions

### Decision 1: Home Directory Resolution

**Decision**: Use `pathlib.Path.home()` to resolve the user's home directory

**Rationale**:
- Cross-platform support built into Python standard library
- Works on Windows (`C:\Users\username`), macOS (`/Users/username`), and Linux (`/home/username`)
- No external dependencies required
- Handles edge cases like missing HOME environment variable on Unix

**Alternatives considered**:
- `os.path.expanduser('~')`: Rejected - older API, `pathlib` is preferred for new code
- `os.environ['HOME']`: Rejected - doesn't work on Windows, fails if env var missing
- `platformdirs.user_config_dir()`: Rejected - we want to move away from platform-specific locations

---

### Decision 2: Config Path Construction

**Decision**: Join `Path.home()` with `.fus` directory name

**Rationale**:
- Simple and predictable: `Path.home() / '.fus'`
- Hidden directory on Unix (starts with dot)
- Clear, memorable path for users
- Easy to document: "Your config is in ~/.fus/"

**Implementation**:
```python
from pathlib import Path

def get_config_path() -> Path:
    return Path.home() / '.fus' / 'ado.yaml'
```

---

### Decision 3: Directory Creation

**Decision**: Create directory on-demand when writing config, with clear error handling

**Rationale**:
- Don't create directory until needed (lazy initialization)
- Use `mkdir(parents=True, exist_ok=True)` for idempotent creation
- Catch `PermissionError` and provide user-friendly error message
- Aligns with existing pattern in `write_config()`

---

### Decision 4: Testing Strategy

**Decision**: Update existing tests to use new path via monkeypatch

**Rationale**:
- Existing tests use `mock_config_dir` fixture
- Update fixture to use `Path.home() / '.fus'` pattern
- Maintain test isolation by monkeypatching `get_config_path()`
- All 212+ tests should pass with minimal changes

---

## Technology References

- **Python pathlib**: https://docs.python.org/3/library/pathlib.html#pathlib.Path.home
- **Python os.path**: https://docs.python.org/3/library/os.path.html#os.path.expanduser
