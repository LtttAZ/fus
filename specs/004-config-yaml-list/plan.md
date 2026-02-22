# Implementation Plan: Config Format Refactor to YAML Native Lists

**Branch**: `004-config-yaml-list` | **Date**: 2026-02-22 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/004-config-yaml-list/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Refactor ADO CLI configuration to store list values (columns, column-names) as YAML native lists instead of comma-separated strings. Update CLI commands to accept multiple `--columns` and `--column-names` options. Reorganize tests into integration and unit directories. Maintain backward compatibility for reading old comma-separated configs.

## Technical Context

**Language/Version**: Python 3.13.2
**Primary Dependencies**: Typer (CLI), PyYAML (config), pytest (testing)
**Storage**: YAML configuration files
**Testing**: pytest with Typer's CliRunner
**Target Platform**: Cross-platform (Windows, macOS, Linux)
**Project Type**: CLI application
**Performance Goals**: Config read/write < 100ms
**Constraints**: Backward compatibility with existing configs
**Scale/Scope**: Single-user CLI tool

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Document-First Development | PASS | Spec and plan completed before implementation |
| II. Test-Driven Development | PASS | Tests will be written before implementation |
| III. Single Responsibility | PASS | CLI defines structure, config classes handle validation |
| IV. Code Quality & Clarity | PASS | Clear naming, explicit over implicit |

## Project Structure

### Documentation (this feature)

```text
specs/004-config-yaml-list/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   └── cli-commands.md
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── cli/
│   └── ado.py           # CLI command definitions (modified)
└── common/
    └── ado_config.py    # Config classes with list support (modified)

tests/
├── integration/
│   └── ado/             # CLI integration tests (moved from tests/ado/)
│       ├── conftest.py
│       ├── test_config_init.py
│       ├── test_config_list.py
│       ├── test_config_set.py
│       ├── test_repo_browse.py
│       ├── test_repo_list.py
│       ├── test_build_list.py
│       └── test_workitem_browse.py
└── unit/
    └── ado/             # Config class unit tests (new)
        └── test_config_classes.py
```

**Structure Decision**: Single project structure. Tests reorganized from `tests/ado/` to `tests/integration/ado/` and `tests/unit/ado/`.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. All constitution principles are satisfied.

## Phase 0: Research Completed

See [research.md](research.md) for detailed findings.

**Key Decisions**:
1. YAML inline list format `[item1, item2]` for compactness
2. Typer's `List[str]` for multiple option support
3. Config classes handle format detection at read time
4. Test organization by type (integration vs unit)
5. CLI-level validation for count matching

## Phase 1: Design Completed

### Data Model
See [data-model.md](data-model.md) for entity definitions and state transitions.

### Contracts
See [contracts/cli-commands.md](contracts/cli-commands.md) for command interface specifications.

### Quickstart
See [quickstart.md](quickstart.md) for migration guide.

## Next Steps

1. Run `/speckit.tasks` to generate task list
2. Run `/speckit.implement` to execute implementation
