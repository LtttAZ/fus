# Tasks: FUS Base64 Encoder

**Input**: Design documents from `/specs/001-fus-base64/`
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and directory structure

- [x] T001 Create `src/cli/fus.py` main entry point with Typer app structure
- [x] T002 Create `tests/fus/` directory for test organization
- [x] T003 [P] Create `scripts/fus.bat` Windows wrapper script

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core base64 encoding utilities that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Implement base64 encoding utilities in `src/common/fus_base64_utils.py`:
  - `encode_file_to_base64(input_path, output_path)` - encode file and write output
  - `split_base64_file(base64_path, split_size, output_prefix)` - split encoded file into chunks
  - Streaming implementation for memory efficiency (1MB chunks)
- [x] T005 Add input validation utilities in `src/common/fus_base64_utils.py`:
  - `validate_input_file(path)` - check exists, is file, readable
  - `validate_split_size(size)` - check positive integer
- [x] T006 Create `tests/fus/test_base64_utils.py` with unit tests for utility functions (16 tests passing)

**Checkpoint**: Foundation ready - base64 encoding/decoding works, validation works

---

## Phase 3: User Story 1 - Encode File to Base64 (Priority: P1) 🎯 MVP

**Goal**: Users can encode any file to base64 format using `fus base64 -f <file>`

**Independent Test**: Run `fus base64 -f test.txt` and verify `test_base64.txt` is created with correct base64 content

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T007 [P] [US1] Create integration test `tests/fus/test_base64.py::test_encode_text_file` - verifies text file encoding
- [x] T008 [P] [US1] Create integration test `tests/fus/test_base64.py::test_encode_binary_file` - verifies binary file encoding
- [x] T009 [P] [US1] Create integration test `tests/fus/test_base64.py::test_missing_file_option` - verifies error when `-f` not provided
- [x] T010 [US1] Create integration test `tests/fus/test_base64.py::test_file_not_found` - verifies error for non-existent file
- [x] T011 [US1] Create integration test `tests/fus/test_base64.py::test_directory_input` - verifies error when path is directory
- [x] T012 [US1] Create integration test `tests/fus/test_base64.py::test_empty_file` - verifies empty output file created for empty input
- [x] T013 [US1] Create integration test `tests/fus/test_base64.py::test_overwrite_existing` - verifies warning when file exists

### Implementation for User Story 1

- [x] T014 [US1] Implement `fus base64` subcommand in `src/cli/fus_base64.py`:
  - Required `-f/--file` option (Path type)
  - Call encoding utility from `fus_base64_utils.py`
  - Create `{input_name}_base64.txt` output file
  - Display success message with output path
- [x] T015 [US1] Wire up `fus_base64.py` to main `fus.py` CLI using `app.add_typer()`
- [x] T016 [US1] Add error handling for missing files with clear message (FR-008)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Split Base64 Output into Chunks (Priority: P2)

**Goal**: Users can split large base64 output into smaller chunks using `--split` option

**Independent Test**: Run `fus base64 -f test.txt --split=4000` and verify split files are created with correct sizes

### Tests for User Story 2 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T017 [P] [US2] Create integration test `tests/fus/test_base64.py::test_split_output` - verifies multiple split files created
- [x] T018 [P] [US2] Create integration test `tests/fus/test_base64.py::test_split_no_split_needed` - verifies no split files when under size
- [x] T019 [P] [US2] Create integration test `tests/fus/test_base64.py::test_split_exact_size` - verifies one split file when exact match

### Implementation for User Story 2

- [x] T020 [US2] Extend `fus base64` command in `src/cli/fus_base64.py`:
  - Add optional `--split` option (int type, positive)
  - When provided, call split utility after encoding
  - Create `{input_name}_base64_split_N.txt` files
- [x] T021 [US2] Display warning when overwriting existing files (FR-011)
- [x] T022 [US2] Add success message showing count of split files created

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Handle Invalid Inputs (Priority: P3)

**Goal**: Users receive clear error messages for invalid inputs

**Independent Test**: Run commands with invalid inputs and verify appropriate error messages

### Tests for User Story 3 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T023 [P] [US3] Create integration test `tests/fus/test_base64.py::test_file_not_found` - verifies error for non-existent file
- [x] T024 [P] [US3] Create integration test `tests/fus/test_base64.py::test_directory_input` - verifies error when path is directory
- [x] T025 [P] [US3] Create integration test `tests/fus/test_base64.py::test_empty_file` - verifies empty output file created for empty input

### Implementation for User Story 3

- [x] T026 [US3] Add directory path detection with error message (FR-008)
- [x] T027 [US3] Add permission denied error handling with message
- [x] T028 [US3] Verify empty file handling creates empty output file (FR-012)

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T029 Run full test suite: `poetry run pytest tests/fus/ -v` (29 tests passing)
- [ ] T025 [P] Update `CLAUDE.md` with FUS CLI information
- [ ] T026 Run quickstart.md validation - verify all examples work
- [x] T027 Add docstrings to all public functions (already done)
- [x] T028 [P] Add type hints throughout codebase (already done)
- [ ] T030 Performance test: Verify 100MB file encodes in under 5 seconds (SC-003)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Depends on encoding from US1
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Error handling improvements

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Core implementation before error handling polish
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel
- All tests for a user story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Create integration test tests/fus/test_base64.py::test_encode_text_file"
Task: "Create integration test tests/fus/test_base64.py::test_encode_binary_file"
Task: "Create integration test tests/fus/test_base64.py::test_missing_file_option"

# After tests fail, implement:
Task: "Implement fus base64 subcommand in src/cli/fus_base64.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2 (adds split functionality)
   - Developer C: User Story 3 (error handling polish)
3. Stories complete and integrate independently

---

## Task Count Summary

| Phase | Tasks | Description |
|-------|-------|-------------|
| Phase 1: Setup | 3 | Project structure, entry points |
| Phase 2: Foundational | 3 | Base64 utilities, validation |
| Phase 3: US1 (P1) | 6 | Encode file to base64 |
| Phase 4: US2 (P2) | 6 | Split output into chunks |
| Phase 5: US3 (P3) | 6 | Error handling |
| Phase 6: Polish | 6 | Documentation, validation |
| **Total** | **30** | |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
