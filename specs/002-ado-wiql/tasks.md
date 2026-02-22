# Implementation Tasks: ADO WIQL Query Management

**Feature**: ADO WIQL Query Management
**Branch**: `002-ado-wiql`
**Generated**: 2026-02-22
**Source**: spec.md, plan.md, data-model.md, contracts/cli-commands.md

---

## Summary

| Metric | Count |
|--------|-------|
| Total Tasks | 28 |
| Setup Tasks | 2 |
| Foundational Tasks | 4 |
| US1 Tasks | 6 |
| US2 Tasks | 7 |
| US3 Tasks | 3 |
| Polish Tasks | 6 |

### User Story Dependencies

```
Phase 1 (Setup) → Phase 2 (Foundational) → Phase 3 (US1) → Phase 4 (US2) → Phase 5 (US3) → Phase 6 (Polish)
                                              ↓                ↓
                                         [Testable MVP]  [Complete Feature]
```

**MVP Scope**: US1 only (alias management without query execution) - provides immediate value
**Full Feature**: US1 + US2 + US3 - complete WIQL query management

---

## Phase 1: Setup

**Goal**: Prepare project structure and dependencies for WIQL feature development.

**Independent Test Criteria**: Project structure exists and dependencies are resolvable.

### Tasks

- [ ] T001 [P] Create tests/integration/ado/ directory for WIQL integration tests
- [ ] T002 [P] Verify azure-devops SDK includes WorkItemTrackingClient (check imports)

---

## Phase 2: Foundational

**Goal**: Build shared infrastructure required by all user stories.

**Independent Test Criteria**: Database operations and client extensions work independently.

### Tasks

- [ ] T003 Create WiqlAlias model in src/common/ado_wiql_store.py with Peewee ORM
- [ ] T004 Implement save_alias(), list_aliases(), remove_alias(), get_query_id() in src/common/ado_wiql_store.py
- [ ] T005 Extend AdoClient with execute_query_by_id() method in src/common/ado_client.py
- [ ] T006 Add wiql configuration properties to AdoConfig in src/common/ado_config.py

---

## Phase 3: User Story 1 - Save/List/Remove Aliases

**Story**: As a developer, I want to save frequently used Azure DevOps query IDs with memorable aliases so that I don't have to remember long query IDs or navigate through the ADO UI to find them.

**Goal**: Implement alias management commands (save, list, remove).

**Independent Test Criteria**: Can save, list, and remove aliases without query execution working.

### Tasks

- [ ] T007 [US1] Add `ado wiql save` command to src/cli/ado.py with --alias and --query-id options
- [ ] T008 [US1] Add `ado wiql list` command to src/cli/ado.py displaying aliases in table format
- [ ] T009 [US1] Add `ado wiql remove` command to src/cli/ado.py with --alias option
- [ ] T010 [US1] Implement alias name validation (alphanumeric, hyphens, underscores, max 50 chars)
- [ ] T011 [US1] Implement query ID UUID format validation
- [ ] T012 [US1] Add duplicate alias error handling with helpful message

---

## Phase 4: User Story 2 - Execute Saved WIQL Queries

**Story**: As a developer, I want to execute a saved WIQL query using its alias and see the results so that I can quickly check work items matching my predefined queries without opening the browser.

**Goal**: Implement query execution by alias with table output.

**Independent Test Criteria**: Can execute saved alias and see work items displayed.

### Tasks

- [ ] T013 [US2] Add `ado wiql` base command with --alias option to src/cli/ado.py
- [ ] T014 [US2] Implement work item table display using Rich library in src/cli/ado.py
- [ ] T015 [US2] Add --top parameter support with default from config (default 50)
- [ ] T016 [US2] Add --open flag for interactive work item selection and browser opening
- [ ] T017 [US2] Handle "alias not found" error with list of available aliases
- [ ] T018 [US2] Handle "no work items found" message for empty queries
- [ ] T019 [US2] Add ADO_PAT validation before API calls

---

## Phase 5: User Story 3 - Execute Ad-hoc WIQL Queries

**Story**: As a developer, I want to execute a WIQL query directly by providing the query ID without saving it as an alias so that I can run one-off queries without cluttering my saved aliases.

**Goal**: Implement direct query execution by query ID.

**Independent Test Criteria**: Can execute query directly by GUID without saving alias.

### Tasks

- [ ] T020 [US3] Add --query-id option to `ado wiql` command in src/cli/ado.py
- [ ] T021 [US3] Handle mutual exclusivity of --alias and --query-id (error if both provided)
- [ ] T022 [US3] Add error when neither --alias nor --query-id is provided

---

## Phase 6: Polish & Cross-Cutting Concerns

**Goal**: Complete error handling, configuration, documentation, and testing.

### Tasks

- [ ] T023 Add WIQL-specific exceptions to src/common/ado_exceptions.py (DuplicateAliasError, AliasNotFoundError, InvalidQueryIdError)
- [ ] T024 Create tests/integration/ado/test_wiql_save.py with tests for save, duplicate handling, validation
- [ ] T025 Create tests/integration/ado/test_wiql_list.py with tests for list and empty list scenarios
- [ ] T026 Create tests/integration/ado/test_wiql_remove.py with tests for remove and idempotent removal
- [ ] T027 Create tests/integration/ado/test_wiql_execute.py with tests for alias execution, query-id execution, --top, --open
- [ ] T028 Create tests/unit/test_ado_wiql_store.py with unit tests for storage operations

---

## Parallel Execution Opportunities

### Within User Story 1 (6 parallel tasks after T006)

```bash
# T007, T008, T009 can run in parallel (different CLI commands)
T007: Add `ado wiql save` command
T008: Add `ado wiql list` command
T009: Add `ado wiql remove` command

# T010, T011, T012 can run in parallel (validation logic)
T010: Alias name validation
T011: Query ID validation
T012: Duplicate alias error handling
```

### Within User Story 2 (7 parallel tasks after US1 complete)

```bash
# T013, T014 can run in parallel
T013: Add base command with --alias
T014: Implement work item table display

# T015, T016, T017, T018, T019 can run in parallel
T015: --top parameter
T016: --open flag
T017: "alias not found" error
T018: "no work items" message
T019: ADO_PAT validation
```

### Within Polish Phase (6 parallel tasks)

```bash
# T023, T024, T025, T026, T027, T028 all independent
```

---

## Implementation Strategy

### MVP First (User Story 1)

Deliver alias management first:
1. Complete Phase 1-2 (foundational infrastructure)
2. Complete Phase 3 (US1: save/list/remove)
3. Test and validate
4. **MVP Complete**: Users can manage query aliases

### Incremental Delivery

1. **Sprint 1**: Phases 1-3 (alias management)
2. **Sprint 2**: Phase 4 (query execution by alias)
3. **Sprint 3**: Phase 5 (ad-hoc queries) + Phase 6 (polish)

### Risk Mitigation

- **Risk**: azure-devops SDK WorkItemTrackingClient API differs from Git/Build clients
  - **Mitigation**: T002 verifies SDK capabilities early
- **Risk**: Query execution performance with large result sets
  - **Mitigation**: T015 implements --top limit from the start
- **Risk**: Alias storage conflicts with existing database
  - **Mitigation**: T003 uses separate table with Peewee ORM (same pattern as repos)

---

## Test Coverage Requirements

### Unit Tests (tests/unit/)

- `test_ado_wiql_store.py`: Storage operations with mocked database

### Integration Tests (tests/integration/ado/)

- `test_wiql_save.py`: Save command, validation, duplicate handling
- `test_wiql_list.py`: List command, empty state, formatting
- `test_wiql_remove.py`: Remove command, idempotent removal
- `test_wiql_execute.py`: Execute by alias, execute by query-id, --top, --open

### Mock Requirements

- Azure DevOps API calls (WorkItemTrackingClient)
- SQLite database (use in-memory for tests)
- webbrowser.open for --open flag tests
- ADO_PAT environment variable

---

## File Locations Summary

| File | Purpose |
|------|---------|
| `src/common/ado_wiql_store.py` | Alias storage operations (NEW) |
| `src/common/ado_client.py` | Extended with execute_query_by_id() |
| `src/common/ado_config.py` | Extended with wiql properties |
| `src/common/ado_exceptions.py` | Extended with WIQL exceptions |
| `src/cli/ado.py` | Extended with wiql subcommands |
| `tests/unit/test_ado_wiql_store.py` | Unit tests for storage (NEW) |
| `tests/integration/ado/test_wiql_*.py` | Integration tests (NEW) |
