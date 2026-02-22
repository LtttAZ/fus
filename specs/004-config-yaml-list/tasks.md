# Tasks: Config Format Refactor to YAML Native Lists

**Feature**: `004-config-yaml-list`
**Branch**: `004-config-yaml-list`
**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)
**Generated**: 2026-02-22

---

## Task Summary

| Metric | Count |
|--------|-------|
| Total Tasks | 28 |
| Parallelizable | 14 |
| Setup Phase | 2 |
| Foundational Phase | 3 |
| User Story 1 (P1) | 6 |
| User Story 2 (P1) | 8 |
| User Story 3 (P2) | 6 |
| Polish Phase | 3 |

---

## Phase 1: Setup

**Goal**: Ensure project structure is ready for implementation

- [ ] T001 Create tests/integration/ado/ directory and move existing tests from tests/ado/
- [ ] T002 Create tests/unit/ado/ directory for new config class unit tests

---

## Phase 2: Foundational

**Goal**: Update config classes to support both YAML list and legacy string formats

- [ ] T003 Update RepoConfig.columns property in src/common/ado_config.py to detect and normalize list vs string formats
- [ ] T004 Update RepoConfig.column_names property in src/common/ado_config.py to detect and normalize list vs string formats
- [ ] T005 [P] Update BuildConfig.columns and BuildConfig.column_names properties in src/common/ado_config.py for format detection
- [ ] T006 [P] Update WiqlConfig.columns and WiqlConfig.column_names properties in src/common/ado_config.py for format detection

---

## Phase 3: User Story 1 - YAML Native List Storage

**Goal**: Store configuration list values as YAML native lists instead of comma-separated strings

**Story**: Users want their ADO CLI configuration to store list values as native YAML lists for better readability and YAML best practices.

**Independent Test Criteria**:
- Running `ado config init` creates config file with YAML list format for columns/column-names
- Config files store `[id, name]` instead of `"id,name"`
- Existing configs with comma-separated strings continue to work (backward compatibility)

- [ ] T007 Update get_default_config() in src/common/ado_config.py to return lists instead of comma-separated strings
- [ ] T008 [US1] Verify T007: Test that default config uses YAML list format
- [ ] T009 [US1] Update src/cli/ado.py config_init command to write lists in YAML format
- [ ] T010 [US1] [P] Create unit test in tests/unit/ado/test_config_classes.py for RepoConfig format detection
- [ ] T011 [US1] [P] Create unit test in tests/unit/ado/test_config_classes.py for BuildConfig format detection
- [ ] T012 [US1] [P] Create unit test in tests/unit/ado/test_config_classes.py for WiqlConfig format detection

---

## Phase 4: User Story 2 - Multiple Option Syntax for CLI

**Goal**: Accept multiple `--columns` and `--column-names` options instead of comma-separated values

**Story**: Users want to specify multiple columns by repeating options (e.g., `--columns id --columns name`) for a more intuitive interface.

**Independent Test Criteria**:
- `ado repo config --columns id --columns name` stores both columns
- `ado repo config --column-names ID --column-names Name` stores both names
- Mismatched column/column-name counts show clear error message
- Empty list validation shows error message

- [ ] T013 [US2] Update repo_config command in src/cli/ado.py to accept List[str] for --columns and --column-names options
- [ ] T014 [US2] Update build_config command in src/cli/ado.py to accept List[str] for --columns and --column-names options
- [ ] T015 [US2] Update wiql_config command in src/cli/ado.py to accept List[str] for --columns and --column-names options
- [ ] T016 [US2] Add empty list validation in all config commands (error: "At least one column is required")
- [ ] T017 [US2] Add column count mismatch validation in all config commands
- [ ] T018 [US2] [P] Update integration test tests/integration/ado/test_config_set.py for new CLI syntax
- [ ] T019 [US2] [P] Update integration test tests/integration/ado/test_repo_list.py if it tests config-dependent behavior
- [ ] T020 [US2] [P] Update integration test tests/integration/ado/test_build_list.py if it tests config-dependent behavior

---

## Phase 5: User Story 3 - Test Reorganization

**Goal**: Move tests from tests/ado/ to tests/integration/ado/ and tests/unit/ado/

**Story**: Developers want tests organized by type (integration vs unit) for better maintainability and clarity.

**Independent Test Criteria**:
- All tests from tests/ado/ are in tests/integration/ado/ or tests/unit/ado/
- All 191+ tests pass after reorganization
- pytest markers work for filtering integration vs unit tests

- [ ] T021 [US3] Move tests/ado/test_config_init.py to tests/integration/ado/ and update imports
- [ ] T022 [US3] Move tests/ado/test_config_list.py to tests/integration/ado/ and update imports
- [ ] T023 [US3] Move tests/ado/test_config_set.py to tests/integration/ado/ and update imports
- [ ] T024 [US3] [P] Move tests/ado/test_repo_browse.py to tests/integration/ado/ and update imports
- [ ] T025 [US3] [P] Move tests/ado/test_repo_list.py to tests/integration/ado/ and update imports
- [ ] T026 [US3] [P] Move tests/ado/test_build_list.py to tests/integration/ado/ and update imports
- [ ] T027 [US3] [P] Move tests/ado/test_workitem_browse.py to tests/integration/ado/ and update imports
- [ ] T028 [US3] Move tests/ado/conftest.py to tests/integration/ado/ and update any relative paths

---

## Phase 6: Polish & Cross-Cutting Concerns

**Goal**: Final validation and cleanup

- [ ] T029 Verify all 191+ tests pass with poetry run pytest
- [ ] T030 [P] Verify backward compatibility: test that old comma-separated configs are read correctly
- [ ] T031 Update spec documents (spec.md, quickstart.md) to reflect any implementation changes

---

## Dependencies

### Story Completion Order

```
Phase 1: Setup
    │
    ▼
Phase 2: Foundational ───────────────────────┐
    │                                          │
    ▼                                          │
Phase 3: US1 (YAML Native List Storage)       │
    │                                          │
    ▼                                          │
Phase 4: US2 (Multiple Option Syntax)         │
    │                                          │
    ▼                                          │
Phase 5: US3 (Test Reorganization) ◄──────────┘
    │
    ▼
Phase 6: Polish
```

**Notes**:
- Phase 2 (Foundational) blocks all user stories - config classes must handle format detection first
- US1 and US2 are both P1 priority and can be worked in parallel after Phase 2
- US3 (Test Reorganization) can be done in parallel with implementation work
- Polish phase must wait for all stories to complete

### Task Dependencies Within Stories

**US1**:
- T007 (update defaults) → T008 (verify defaults)
- T003-T006 (format detection) → T010-T012 (unit tests)

**US2**:
- T013 (repo config) → T018 (repo config tests)
- T014 (build config) → T019 (build config tests)
- T015 (wiql config) → T020 (wiql config tests)
- T016-T017 (validation) must be done together with T013-T015

**US3**:
- T021-T023 (config tests) can be done in parallel with T024-T028 (other tests)
- T028 (conftest.py) should be done early as it provides shared fixtures

---

## Parallel Execution Examples

### Example 1: Foundational Phase (Max Parallelism: 3)

```bash
# Worker 1: RepoConfig
T003 - Update RepoConfig columns/column_names

# Worker 2: BuildConfig
T005 - Update BuildConfig columns/column_names

# Worker 3: WiqlConfig
T006 - Update WiqlConfig columns/column_names
```

### Example 2: User Story 2 (Max Parallelism: 3)

```bash
# Worker 1: Repo
T013 - Update repo_config command

# Worker 2: Build
T014 - Update build_config command

# Worker 3: WIQL
T015 - Update wiql_config command
```

### Example 3: Test Reorganization (Max Parallelism: 5)

```bash
# Worker 1
T021 - Move test_config_init.py

# Worker 2
T022 - Move test_config_list.py

# Worker 3
T023 - Move test_config_set.py

# Worker 4
T024, T025 - Move repo tests

# Worker 5
T026, T027, T028 - Move build, workitem, conftest
```

---

## Implementation Strategy

### MVP Scope (Complete US1 First)

The MVP delivers YAML native list storage:
1. Phase 1: Setup
2. Phase 2: Foundational (config classes)
3. Phase 3: US1 (YAML list storage)
4. Partial Phase 6: Verify tests pass

### Incremental Delivery

**Sprint 1**: Phases 1-3 (Config format + storage)
- Users can run `ado config init` and get YAML list format
- Old configs continue to work
- Unit tests verify format detection

**Sprint 2**: Phase 4 (CLI syntax)
- Users can use `--columns id --columns name` syntax
- Validation prevents empty lists and count mismatches
- Integration tests updated

**Sprint 3**: Phase 5-6 (Test reorganization + polish)
- All tests moved to new structure
- All 191+ tests pass
- Documentation updated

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
