# Implementation Plan: ADO Config Project Switch

**Branch**: `006-config-project-switch` | **Date**: 2026-02-25 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/006-config-project-switch/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Add project switching capability to the ADO CLI. Users can maintain a list of frequently-used projects and quickly switch between them using an interactive numbered list. Commands: `ado project` (show current), `ado project list` (show all), `ado project add <name>` (add to list), `ado project remove <name>` (remove from list), `ado project switch` (interactive switch).

## Technical Context

**Language/Version**: Python 3.13.2
**Primary Dependencies**: Typer (CLI framework), PyYAML (config format)
**Storage**:
- Active project: YAML config in ~/.fus/ado.yaml
- Projects list: SQLite database in ~/.fus/ado.db (shared with repo cache)
**Testing**: pytest with Typer CliRunner for integration tests
**Target Platform**: Windows, macOS, Linux (cross-platform CLI)
**Project Type**: CLI tool
**Performance Goals**: Commands execute in <1 second, interactive switch in <5 seconds total
**Constraints**: Must work in all terminal types (Windows Command Prompt, PowerShell, Git Bash, Linux/macOS terminals)
**Scale/Scope**: Single user, local config, no concurrent access concerns

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| Document-First Development | ✅ PASS | Feature spec already written and reviewed |
| Test-Driven Development | ✅ PASS | Will create tests before implementation |
| Single Responsibility | ✅ PASS | CLI commands will delegate to common modules |
| Code Quality & Clarity | ✅ PASS | Following existing patterns in codebase |

**No violations detected. Proceeding to design phase.**

## Project Structure

### Documentation (this feature)

```text
specs/006-config-project-switch/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (skipped - no new technologies)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output - CLI command contracts
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── cli/
│   └── ado.py              # Add new `ado project` command group and subcommands
└── common/
    ├── ado_config.py       # Existing - for reading/writing active project
    └── ado_project_db.py   # NEW - SQLite database for projects list

tests/
└── ado/                    # Integration tests for CLI commands
    ├── test_project_switch.py
    ├── test_project_add.py
    ├── test_project_remove.py
    └── test_project_list.py
```

**Structure Decision**: Following existing pattern - CLI commands in `src/cli/ado.py`, business logic in `src/common/ado_config.py`. No new modules needed.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | No violations | Following established patterns |
