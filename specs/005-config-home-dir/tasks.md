# Tasks: Config Files in Home Directory

**Feature**: `005-config-home-dir`
**Branch**: `005-config-home-dir`
**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)
**Generated**: 2026-02-22

---

## Task Summary

| Metric | Count |
|--------|-------|
| Total Tasks | 12 |
| Parallelizable | 4 |
| Setup Phase | 1 |
| Foundational Phase | 2 |
| User Story 1 (P1) | 4 |
| User Story 2 (P1) | 3 |
| Polish Phase | 2 |

---

## Phase 1: Setup

**Goal**: Ensure implementation environment is ready

- [ ] T001 Review current implementation of `get_config_path()` in `src/common/ado_config.py`

---

## Phase 2: Foundational

**Goal**: Update config path resolution to use home directory

- [ ] T002 Update `get_config_path()` in `src/common/ado_config.py` to return `Path.home() / '.fus' / 'ado.yaml'`
- [ ] T003 Add permission error handling to `write_config()` in `src/common/ado_config.py` for directory creation failures

---

## Phase 3: User Story 1 - Unified Config Location

**Goal**: Store all config files in `~/.fus/` across all platforms

**Story**: Users want config files in a single, predictable location regardless of OS.

**Independent Test Criteria**:
- Running `ado config init` creates config at `~/.fus/ado.yaml`
- Directory is auto-created if it doesn't exist
- Permission errors show clear messages

- [ ] T004 [US1] Update `mock_config_dir` fixture in `tests/integration/ado/conftest.py` to use new path pattern
- [ ] T005 [US1] [P] Run integration tests to verify config commands work with new path: `poetry run pytest tests/integration/ado/test_config_init.py -v`
- [ ] T006 [US1] [P] Run integration tests to verify config commands work with new path: `poetry run pytest tests/integration/ado/test_config_refactor.py -v`
- [ ] T007 [US1] Run unit tests to verify config classes work with new path: `poetry run pytest tests/unit/ado/test_config_classes.py -v`

---

## Phase 4: User Story 2 - Cross-Platform Consistency

**Goal**: Same relative path on Windows, macOS, and Linux

**Story**: Developers want consistent config paths across all platforms.

**Independent Test Criteria**:
- Path resolves correctly on all platforms
- Same relative structure: `~/.fus/ado.yaml`

- [ ] T008 [US2] [P] Create unit test to verify `get_config_path()` returns correct path structure
- [ ] T009 [US2] [P] Create unit test to verify path parent directory is `.fus`
- [ ] T010 [US2] [P] Create unit test to verify path filename is `ado.yaml`

---

## Phase 5: Polish & Cross-Cutting Concerns

**Goal**: Final validation and full test suite verification

- [ ] T011 Verify all 212+ tests pass: `poetry run pytest tests/ -v`
- [ ] T012 Verify CLI works end-to-end: `poetry run python -m src.cli.ado config init --help`

---

## Dependencies

### Story Completion Order

```
Phase 1: Setup
    │
    ▼
Phase 2: Foundational ───────────────────┐
    │                                      │
    ▼                                      │
Phase 3: US1 (Unified Config Location)    │
    │                                      │
    ▼                                      │
Phase 4: US2 (Cross-Platform Consistency) │
    │                                      │
    ▼                                      │
Phase 5: Polish ◄─────────────────────────┘
```

**Notes**:
- Phase 2 (Foundational) blocks all user stories - path must be updated first
- US1 and US2 are both P1 and can be worked in parallel after Phase 2
- Polish phase must wait for all stories to complete

### Task Dependencies Within Stories

**US1**:
- T004 (update fixture) → T005, T006, T007 (run tests)

**US2**:
- T002 (path implementation) → T008, T009, T010 (path verification tests)

---

## Parallel Execution Examples

### Example 1: Test Execution (Max Parallelism: 3)

```bash
# After T004 is complete:
T005 - Run config init tests
T006 - Run config refactor tests
T007 - Run unit tests
```

### Example 2: Path Verification Tests (Max Parallelism: 3)

```bash
# After T002 is complete:
T008 - Test path structure
T009 - Test parent directory
T010 - Test filename
```

---

## Implementation Strategy

### MVP Scope (Complete Phase 2 + US1)

The MVP delivers the core functionality:
1. Phase 1: Review current implementation
2. Phase 2: Update path resolution
3. Phase 3: US1 (Unified config location with tests)
4. Partial Phase 5: Verify core tests pass

### Incremental Delivery

**Sprint 1**: Phases 1-3 (Core path change)
- Update `get_config_path()` to use home directory
- Update test fixtures
- Verify config commands work

**Sprint 2**: Phase 4 (Cross-platform verification)
- Add path structure unit tests
- Verify platform consistency

**Sprint 3**: Phase 5 (Polish)
- Full test suite verification
- End-to-end CLI testing

---

## Task Checklist Format Reference

All tasks follow the strict format:
```
- [ ] T### [P] [US#] Description with file path
```

- **T###**: Sequential task ID (T001, T002, ...)
- **[P]**: Parallelizable marker (omit if sequential)
- **[US#]**: User Story label (omit for setup/foundational/polish)
- **Description**: Clear action with exact file path
