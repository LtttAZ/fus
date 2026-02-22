# Feature Specification: Config Format Refactor to YAML Native Lists

**Feature Branch**: `004-config-yaml-list`
**Created**: 2026-02-22
**Status**: Draft
**Input**: User description: "for `ado config` and `ado <command> config` there are values that uses \"comma separated strings\". refactor them to use \"yaml native list\". Also when updating tests, move old tests under tests/ado to tests/integration and tests/units"

## User Scenarios & Testing

### User Story 1 - YAML Native List Storage (Priority: P1)

As a user, I want my ADO CLI configuration to store list values (columns and column-names) as native YAML lists rather than comma-separated strings, so that the configuration file is more readable, easier to edit manually, and follows YAML best practices.

**Why this priority**: YAML native lists are standard practice, more readable, and easier to validate. This is a foundational change that affects all display-related configuration.

**Independent Test**: Can be tested by running any config command and verifying the resulting ado.yaml file stores lists as YAML arrays (e.g., `[id, name]` or multi-line format) instead of comma-separated strings.

**Acceptance Scenarios**:

1. **Given** a user runs `ado config init`, **When** the configuration file is created, **Then** `repo.columns`, `repo.column-names`, `build.columns`, `build.column-names`, `wiql.columns`, and `wiql.column-names` are stored as YAML native lists
2. **Given** a user runs `ado repo config --columns id --columns name`, **When** the configuration is saved, **Then** the value is stored as a YAML list `[id, name]` not as a comma-separated string
3. **Given** an existing config file with comma-separated string values, **When** the system reads the config, **Then** it continues to work (backward compatibility) while new writes use native list format

---

### User Story 2 - Multiple Option Syntax for CLI (Priority: P1)

As a user, I want to specify multiple columns by repeating the `--columns` option (e.g., `--columns id --columns name`), so that I don't have to remember comma-separated syntax and the interface is more intuitive.

**Why this priority**: Repeating options is standard CLI practice and eliminates ambiguity with values that might contain commas. Aligns with common patterns in tools like kubectl and docker.

**Independent Test**: Can be tested by verifying that `ado repo config --columns id --columns name` correctly sets both columns in the config.

**Acceptance Scenarios**:

1. **Given** a user wants to set multiple columns, **When** they run `ado repo config --columns id --columns name`, **Then** both columns are stored in the configuration
2. **Given** a user wants to set multiple column names, **When** they run `ado repo config --column-names "ID" --column-names "Name"`, **Then** both names are stored in the configuration
3. **Given** mismatched counts of columns and column-names are provided, **When** the command executes, **Then** an error is shown with a clear message about the mismatch

---

### User Story 3 - Test Reorganization (Priority: P2)

As a developer, I want tests organized into integration and unit test directories, so that I can quickly identify what type of tests I'm running and maintain a clean separation between testing concerns.

**Why this priority**: Cleaner organization improves maintainability and makes it clearer what each test covers. Integration tests verify end-to-end behavior while unit tests test individual components in isolation.

**Independent Test**: Can be verified by running the test suite and confirming all tests pass from their new locations.

**Acceptance Scenarios**:

1. **Given** the test suite is reorganized, **When** all tests are run, **Then** tests from `tests/ado/` are located in either `tests/integration/ado/` or `tests/unit/ado/`
2. **Given** the new directory structure, **When** running pytest with `-m integration` or `-m unit` markers, **Then** only the appropriate tests execute
3. **Given** the test reorganization is complete, **When** imports are updated, **Then** all 191+ tests continue to pass

---

## Clarifications

### Session 2026-02-22

- Q: How should backward compatibility with old comma-separated configs be handled? → A: Auto-migrate old configs to new format on first write (ignore old configs after migration)

### Edge Cases

- **Resolved**: Old configs with comma-separated strings will be auto-migrated to YAML list format on the first write operation
- What happens when mixing old and new syntax in the same config file? (Auto-migration normalizes entire file)
- **Resolved**: Empty lists are rejected with an error message (at least one column is required)
- **Resolved**: Column values are preserved as-is, spaces allowed in quoted values
- **Resolved**: Only new multi-option syntax (`--columns id --columns name`) is supported, comma-separated values in single option are not supported

## Requirements

### Functional Requirements

- **FR-001**: The `columns` and `column-names` configuration values MUST be stored as YAML native lists in ado.yaml
- **FR-002**: The CLI MUST accept multiple `--columns` and `--column-names` options (e.g., `--columns id --columns name`)
- **FR-003**: The system MUST maintain backward compatibility with existing comma-separated string configs (read-only)
- **FR-004**: The default configuration generated by `ado config init` MUST use YAML list format
- **FR-005**: The `RepoConfig`, `BuildConfig`, and `WiqlConfig` classes MUST return lists from their `columns` and `column_names` properties regardless of storage format
- **FR-006**: The system MUST validate that the count of columns matches the count of column-names
- **FR-007**: The test files currently in `tests/ado/` MUST be moved to appropriate `tests/integration/` and `tests/unit/` directories
- **FR-008**: All test imports MUST be updated to work from their new locations
- **FR-009**: All 191+ existing tests MUST continue to pass after reorganization

### Key Entities

- **Configuration Values**: `repo.columns`, `repo.column-names`, `build.columns`, `build.column-names`, `wiql.columns`, `wiql.column-names`
- **Config Classes**: `RepoConfig`, `BuildConfig`, `WiqlConfig`, `AdoConfig`
- **CLI Commands**: `ado config init`, `ado repo config`, `ado build config`, `ado wiql config`
- **Test Suites**: Integration tests (CLI behavior), Unit tests (config class behavior)

## Success Criteria

### Measurable Outcomes

- **SC-001**: Configuration file uses YAML native list format for all list values
- **SC-002**: Users can specify multiple columns using repeated `--columns` options
- **SC-003**: 100% of existing tests pass after test reorganization
- **SC-004**: Backward compatibility is maintained for reading old comma-separated config formats
- **SC-005**: All list configuration values are readable and editable without knowing comma-separated syntax
