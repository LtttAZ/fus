# Tasks: ADO Config Project Switch

**Feature**: `006-config-project-switch`
**Branch**: `006-config-project-switch`
**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)
**Generated**: 2026-02-25

---

## Task Summary

| Metric | Count |
|--------|-------|
| Total Tasks | 16 |
| Parallelizable | 6 |
| Setup Phase | 1 |
| Foundational Phase | 1 |
| User Story 1 (P1) | 5 |
| User Story 2 (P1) | 5 |
| User Story 3 (P2) | 2 |
| Polish Phase | 2 |

---

## Phase 1: Setup

**Goal**: Minimal setup - project structure already exists

- [x] T001 Review existing database module pattern in `src/common/ado_repo_db.py`

---

## Phase 2: Foundational

**Goal**: Create the database module for projects list

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T002 Create `src/common/ado_project_db.py` with Peewee model and CRUD operations (add_project, remove_project, list_projects, project_exists)

**Checkpoint**: Database module ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Interactive Project Switching (Priority: P1) 🎯 MVP

**Goal**: Users can interactively switch between projects using a numbered list

**Independent Test**: Run `ado project switch` and verify a numbered list appears with configured projects, and typing a number updates the active project

### Tests for User Story 1 (TDD)

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T003 [P] [US1] Create integration test for `ado project switch` command in `tests/ado/test_project_switch.py`

### Implementation for User Story 1

- [x] T004 [US1] Add `project_switch()` command handler in `src/cli/ado.py`
- [x] T005 [US1] Implement interactive selection logic with input validation in `src/cli/ado.py`
- [x] T006 [US1] Add active project update logic in `src/cli/ado.py`

**Checkpoint**: `ado project switch` command works end-to-end

---

## Phase 4: User Story 2 - Manage Project List (Priority: P1)

**Goal**: Users can add, remove, and list projects in the switchable list

**Independent Test**: Run `ado project add <name>` and `ado project remove <name>` and verify the projects list in the database is updated correctly

### Tests for User Story 2 (TDD)

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T007 [P] [US2] Create integration test for `ado project add` command in `tests/ado/test_project_add.py`
- [x] T008 [P] [US2] Create integration test for `ado project remove` command in `tests/ado/test_project_remove.py`
- [x] T009 [P] [US2] Create integration test for `ado project list` command in `tests/ado/test_project_list.py`

### Implementation for User Story 2

- [x] T010 [US2] Add `project add` command handler in `src/cli/ado.py`
- [x] T011 [US2] Add `project remove` command handler in `src/cli/ado.py`
- [x] T012 [US2] Add `project list` command handler in `src/cli/ado.py`

**Checkpoint**: All project management commands work (add, remove, list)

---

## Phase 5: User Story 3 - View Current Project (Priority: P2)

**Goal**: Users can quickly see which project is currently active

**Independent Test**: Run `ado project` and verify the current active project name is displayed

### Tests for User Story 3 (TDD)

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T013 [US3] Create integration test for `ado project` command (no subcommand) in `tests/ado/test_project_show.py`

### Implementation for User Story 3

- [x] T014 [US3] Add `project_app` callback handler for `ado project` (no subcommand) in `src/cli/ado.py`

**Checkpoint**: `ado project` shows current active project

---

## Phase 6: Polish & Cross-Cutting Concerns

**Goal**: Final validation and documentation updates

- [x] T015 Verify all tests pass: `poetry run pytest tests/ado/test_project_*.py -v`
- [x] T016 Update design documents if implementation differs from spec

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
Phase 3: US1 (Interactive Switch)         │
    │                                      │
    ▼                                      │
Phase 4: US2 (Manage Project List)        │
    │                                      │
    ▼                                      │
Phase 5: US3 (View Current Project)       │
    │                                      │
    ▼                                      │
Phase 6: Polish ◄─────────────────────────┘
```

**Notes**:
- Phase 2 (Foundational) blocks all user stories - database module must exist first
- US1 and US2 are both P1; US1 is listed first as it's the MVP core feature
- US3 can be worked in parallel after Phase 2 completes
- Polish phase must wait for all stories to complete

### Task Dependencies Within Stories

**US1 (Interactive Switch)**:
- T002 (database module) → T003 (test) → T004, T005, T006 (implementation)

**US2 (Manage List)**:
- T002 (database module) → T007, T008, T009 (tests) → T010, T011, T012 (implementation)

**US3 (View Current)**:
- T013 (test) → T014 (implementation)

---

## Parallel Execution Examples

### Example 1: Test Execution (Max Parallelism: 3)

```bash
# After T002 is complete, for US2:
T007 - Test project add
T008 - Test project remove
T009 - Test project list
```

### Example 2: Implementation After Tests (Max Parallelism: 3)

```bash
# After T007, T008, T009 complete:
T010 - Implement project add
T011 - Implement project remove
T012 - Implement project list
```

---

## Implementation Strategy

### MVP Scope (Complete Phase 2 + US1)

The MVP delivers the core interactive switching functionality:
1. Phase 1: Review existing patterns
2. Phase 2: Create database module
3. Phase 3: US1 (Interactive project switch)
4. Partial Phase 6: Verify core tests pass

### Incremental Delivery

**Sprint 1**: Phases 1-3 (Core switch feature)
- Create `ado_project_db.py` with Peewee model
- Implement `ado project switch` command
- Verify switching works end-to-end

**Sprint 2**: Phase 4 (List management)
- Implement `ado project add`, `remove`, `list` commands
- All CRUD operations functional

**Sprint 3**: Phase 5-6 (View current + Polish)
- Implement `ado project` (no subcommand)
- Full test suite verification
- Documentation update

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
