# Implementation Plan: Config Files in Home Directory

**Branch**: `005-config-home-dir` | **Date**: 2026-02-22 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/005-config-home-dir/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Change ADO CLI configuration file location from platform-specific paths to a unified home directory location (`~/.fus/ado.yaml`) across all operating systems (Windows, macOS, Linux). Provide clear error handling for permission issues and maintain backward compatibility through clean break (no migration).

## Technical Context

**Language/Version**: Python 3.13.2
**Primary Dependencies**: pathlib (standard library), PyYAML
**Storage**: YAML configuration files in user's home directory
**Testing**: pytest with Typer's CliRunner
**Target Platform**: Cross-platform (Windows, macOS, Linux)
**Project Type**: CLI application
**Performance Goals**: Config path resolution < 1ms
**Constraints**: Must handle permission errors gracefully
**Scale/Scope**: Single-user CLI tool

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Document-First Development | PASS | Spec and plan completed before implementation |
| II. Test-Driven Development | PASS | Tests will verify path change |
| III. Single Responsibility | PASS | Path resolution in config module |
| IV. Code Quality & Clarity | PASS | Clear path construction |

## Project Structure

### Documentation (this feature)

```text
specs/005-config-home-dir/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   └── config-path.md
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
└── common/
    └── ado_config.py    # Modified: get_config_path() function

tests/
├── integration/
│   └── ado/
│       ├── conftest.py  # Modified: mock_config_dir fixture
│       └── test_*.py    # Updated to use new path
└── unit/
    └── ado/
        └── test_config_classes.py  # Updated if needed
```

**Structure Decision**: Single project structure. Changes are localized to `get_config_path()` function in `ado_config.py`.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. All constitution principles are satisfied.

## Phase 0: Research Completed

See [research.md](research.md) for detailed findings.

**Key Decisions**:
1. Use `pathlib.Path.home()` for cross-platform home directory resolution
2. Config path: `Path.home() / '.fus' / 'ado.yaml'`
3. Directory created on-demand with `mkdir(parents=True, exist_ok=True)`
4. No automatic migration from old locations (clean break)

## Phase 1: Design Completed

### Data Model
See [data-model.md](data-model.md) for path structure and state transitions.

### Contracts
See [contracts/config-path.md](contracts/config-path.md) for path resolution contract.

### Quickstart
See [quickstart.md](quickstart.md) for user migration guide.

## Next Steps

1. Run `/speckit.tasks` to generate task list
2. Run `/speckit.implement` to execute implementation
