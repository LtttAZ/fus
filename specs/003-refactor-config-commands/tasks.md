# Implementation Tasks: Refactor Config Commands to Subcommand Level

**Feature**: Refactor Config Commands to Subcommand Level
**Branch**: `003-refactor-config-commands`
**Generated**: 2026-02-22
**Source**: spec.md, plan.md, contracts/cli-commands.md

---

## Summary

| Metric | Count |
|--------|-------|
| Total Tasks | 20 |
| Setup Tasks | 2 |
| Foundational Tasks | 1 |
| US1 Tasks | 4 |
| US2 Tasks | 3 |
| US3 Tasks | 3 |
| US4 Tasks | 3 |
| Polish Tasks | 4 |

### User Story Dependencies

```
Phase 1 (Setup) → Phase 2 (Foundational) → Phase 3 (US1) → Phase 4 (US2) → Phase 5 (US3) → Phase 6 (US4) → Phase 7 (Polish)
                                                   ↓
                                              [Testable MVP]
```

**MVP Scope**: US1 only (simplified global config) - provides immediate value of clearer command structure
**Full Feature**: All user stories - complete config command reorganization

---

## Phase 1: Setup

**Goal**: Prepare test infrastructure for config refactor.

**Independent Test Criteria**: Test file structure exists.

### Tasks

- [X] T001 [P] Create tests/integration/ado/ directory if not exists
- [X] T002 [P] Create tests/integration/ado/test_config_refactor.py test file with test skeletons

---

## Phase 2: Foundational

**Goal**: Create shared helper for config subcommands.

**Independent Test Criteria**: Config update logic works independently.

### Tasks

- [X] T003 Extract reusable config update helper in src/cli/ado.py for subcommand config operations

---

## Phase 3: User Story 1 - Simplified Global Config (P1)

**Story**: As a developer, I want the `ado config` command to only handle global connection settings (org, project, server) so that I don't have to navigate through numerous options when configuring basic ADO connectivity.

**Goal**: Remove domain-specific options from `ado config set` and add helpful error messages.

**Independent Test Criteria**: Can run `ado config set --org myorg` successfully, and old options show helpful errors.

### Tasks

- [X] T004 [US1] Remove --repo.*, --build.*, --wiql.* options from config_set() function in src/cli/ado.py
- [X] T005 [US1] Add validation in config_set() to reject old-style options with helpful error messages in src/cli/ado.py
- [X] T006 [US1] Update config_set() help text to only show --project, --org, --server in src/cli/ado.py
- [X] T007 [US1] Add integration tests for simplified global config in tests/integration/ado/test_config_refactor.py

---

## Phase 4: User Story 2 - Repository-Specific Config (P2)

**Story**: As a developer, I want to configure repository display settings via `ado repo config` so that repository-related configuration is logically grouped with repository commands.

**Goal**: Add `ado repo config` subcommand with --columns, --column-names, --open options.

**Independent Test Criteria**: Can run `ado repo config --columns id,name` and settings are saved to repo: section.

### Tasks

- [X] T008 [US2] Add repo_config Typer subcommand to repo_app in src/cli/ado.py with --columns, --column-names, --open options
- [X] T009 [US2] Implement repo config validation (columns/column-names count match, open is true/false) in src/cli/ado.py
- [X] T010 [US2] Add integration tests for repo config command in tests/integration/ado/test_config_refactor.py

---

## Phase 5: User Story 3 - Build-Specific Config (P3)

**Story**: As a developer, I want to configure build display settings via `ado build config` so that build-related configuration is grouped with build commands.

**Goal**: Add `ado build config` subcommand with --columns, --column-names, --open, --top options.

**Independent Test Criteria**: Can run `ado build config --top 25` and settings are saved to build: section.

### Tasks

- [X] T011 [US3] Add build_config Typer subcommand to build_app in src/cli/ado.py with --columns, --column-names, --open, --top options
- [X] T012 [US3] Implement build config validation (columns/column-names count match, open is true/false, top is positive int) in src/cli/ado.py
- [X] T013 [US3] Add integration tests for build config command in tests/integration/ado/test_config_refactor.py

---

## Phase 6: User Story 4 - WIQL-Specific Config (P4)

**Story**: As a developer, I want to configure WIQL query display settings via `ado wiql config` so that WIQL-related configuration is grouped with WIQL commands.

**Goal**: Add `ado wiql config` subcommand with --columns, --column-names, --open, --top options.

**Independent Test Criteria**: Can run `ado wiql config --top 100` and settings are saved to wiql: section.

### Tasks

- [X] T014 [US4] Add wiql_config Typer subcommand to wiql_app in src/cli/ado.py with --columns, --column-names, --open, --top options
- [X] T015 [US4] Implement wiql config validation (columns/column-names count match, open is true/false, top is positive int) in src/cli/ado.py
- [X] T016 [US4] Add integration tests for wiql config command in tests/integration/ado/test_config_refactor.py

---

## Phase 7: Polish & Cross-Cutting Concerns

**Goal**: Complete error handling, backward compatibility, documentation, and final tests.

### Tasks

- [X] T017 Add integration tests for old-style option error messages in tests/integration/ado/test_config_refactor.py
- [X] T018 Add integration tests for config file preservation (existing values not modified) in tests/integration/ado/test_config_refactor.py
- [X] T019 Verify all help messages are clear and consistent in src/cli/ado.py
- [X] T020 Run full test suite to ensure no regressions in existing functionality

---

## Parallel Execution Opportunities

### Within Phase 3 (US1) - 4 parallel tasks after T003

```bash
# T004, T005, T006, T007 can run in sequence or with some overlap
T004: Remove old options
T005: Add error handling
T006: Update help text
T007: Add tests
```

### Within Phase 4, 5, 6 (US2, US3, US4) - 3 tasks each, can run in parallel

```bash
# US2, US3, US4 are independent and can run in parallel
# Within each:
T008/T011/T014: Add subcommand
T009/T012/T015: Add validation
T010/T013/T016: Add tests
```

### Within Phase 7 (Polish) - 4 parallel tasks

```bash
# T017, T018, T019, T020 all independent
T017: Test error messages
T018: Test config preservation
T019: Verify help text
T020: Run full test suite
```

---

## Implementation Strategy

### MVP First (User Story 1)

Deliver simplified global config first:
1. Complete Phase 1-2 (setup and foundational)
2. Complete Phase 3 (US1: simplified global config)
3. Test and validate
4. **MVP Complete**: Users can no longer use old confusing syntax, get helpful errors

### Incremental Delivery

1. **Sprint 1**: Phases 1-3 (simplified global config)
2. **Sprint 2**: Phases 4-6 (repo, build, wiql config - can be parallel)
3. **Sprint 3**: Phase 7 (polish and final testing)

### Risk Mitigation

- **Risk**: Users have scripts using old syntax
  - **Mitigation**: T005 implements helpful error messages directing to new syntax
- **Risk**: Config file corruption during migration
  - **Mitigation**: T018 tests config preservation, file format unchanged
- **Risk**: Validation inconsistency between old and new commands
  - **Mitigation**: Reuse existing Config classes for validation

---

## Test Coverage Requirements

### Integration Tests (tests/integration/ado/test_config_refactor.py)

- Global config only accepts --project, --org, --server
- Old-style options show helpful error messages
- Repo config saves to repo: section
- Build config saves to build: section
- WIQL config saves to wiql: section
- Config file preservation (existing values not modified)
- Validation errors (column count mismatch, invalid top, etc.)

### Existing Tests

- All existing tests should continue to pass (config file format unchanged)
- May need to update test calls that use old `ado config set --repo.columns` style

---

## File Locations Summary

| File | Purpose | Change Type |
|------|---------|-------------|
| `src/cli/ado.py` | Main CLI file with all commands | MODIFIED |
| `tests/integration/ado/test_config_refactor.py` | Integration tests for config refactor | NEW |
| `src/common/ado_config.py` | Config classes (validation logic) | NO CHANGE |

---

## Command Mapping Reference

| Old Command | New Command | Task |
|-------------|-------------|------|
| `ado config set --repo.columns` | `ado repo config --columns` | T008 |
| `ado config set --repo.column-names` | `ado repo config --column-names` | T008 |
| `ado config set --repo.open` | `ado repo config --open` | T008 |
| `ado config set --build.columns` | `ado build config --columns` | T011 |
| `ado config set --build.column-names` | `ado build config --column-names` | T011 |
| `ado config set --build.open` | `ado build config --open` | T011 |
| `ado config set --build.top` | `ado build config --top` | T011 |
| `ado config set --wiql.columns` | `ado wiql config --columns` | T014 |
| `ado config set --wiql.column-names` | `ado wiql config --column-names` | T014 |
| `ado config set --wiql.open` | `ado wiql config --open` | T014 |
| `ado config set --wiql.top` | `ado wiql config --top` | T014 |
| `ado config set --org` | `ado config set --org` | Unchanged |
| `ado config set --project` | `ado config set --project` | Unchanged |
| `ado config set --server` | `ado config set --server` | Unchanged |
