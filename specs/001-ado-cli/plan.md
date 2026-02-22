# Implementation Plan: Azure DevOps CLI Automation

**Branch**: `001-ado-cli` | **Date**: 2026-02-22 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-ado-cli/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Build a CLI tool named `ado` that automates Azure DevOps workflows by eliminating manual navigation to the ADO web interface. The tool provides three core capabilities: (1) opening the current git repository in ADO directly from the command line, (2) jumping to specific work items by ID, and (3) managing configuration for organization, project, and server settings. Implementation follows the existing project patterns using Python with Typer, pytest for testing, and a segregated CLI/common module architecture.

## Technical Context

**Language/Version**: Python 3.13.2 (strictly enforced per constitution)
**Primary Dependencies**: Typer (CLI framework), pydantic-settings (config validation), platformdirs (cross-platform config paths), PyYAML (config format)
**Storage**: YAML configuration files in user's config directory (no database needed)
**Testing**: pytest with Typer's CliRunner for integration tests
**Target Platform**: Windows (Command Prompt, PowerShell, Git Bash), macOS, Ubuntu, Red Hat Enterprise Linux
**Project Type**: CLI tool
**Performance Goals**: Commands execute in under 5 seconds (primarily browser launch time)
**Constraints**: No authentication handling (relies on existing browser session); git must be installed for repo commands
**Scale/Scope**: Single-user local CLI; configuration stored per-user, not per-repository

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Document-First Development | ✅ PASS | Design document (spec.md) completed and approved before planning |
| II. Test-Driven Development (TDD) | ✅ PASS | Plan includes test phase before implementation; spec defines testable acceptance scenarios |
| III. Single Responsibility | ✅ PASS | CLI entry points will delegate to common modules; config class will centralize validation |
| IV. Code Quality & Clarity | ✅ PASS | Clear naming conventions established; error messages specified in requirements |

**Gate Result**: ✅ ALL PRINCIPLES SATISFIED - Proceed to Phase 0

## Project Structure

### Documentation (this feature)

```text
specs/001-ado-cli/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── cli/
│   └── ado.py           # CLI entry point with command definitions
├── common/
│   ├── ado_config.py    # Configuration class with validation
│   └── git_utils.py     # Git remote parsing utilities

tests/
├── integration/
│   ├── test_config_set.py
│   ├── test_repo_browse.py
│   └── test_workitem_browse.py
└── unit/
    └── test_git_utils.py
```

**Structure Decision**: Single project structure following existing project conventions. CLI module defines Typer commands only; common modules contain business logic. Tests organized by command groups per constitution guidelines.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations - all constitution principles satisfied.
