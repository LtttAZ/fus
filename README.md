# fus [ARCHIVED]

> **⚠️ This repository is archived and no longer maintained.**
>
> The functionality from this project has been moved into my current company. This repository remains available for reference.

A collection of Python CLI tools for automating manual or complex tasks at work.

Originally developed in my free time using [Claude Code](https://claude.ai/code) to streamline repetitive workflows and simplify day-to-day operations.

## Why "fus"?

Named after *Fus* — the first word of the **Unrelenting Force** shout (Thu'um) from Skyrim.

> *"Fus"* — Force

Just as the dragonborn's shout pushes obstacles aside with unstoppable momentum, these CLI tools push tedious tasks forward — getting things done with unrelenting efficiency.

## Requirements

- Python 3.13.2 (exact version)
- Poetry for dependency management

## Technology Stack

- **CLI Framework**: Typer - Modern CLI framework with type hints and built-in testing support
- **Configuration Management**:
  - pydantic-settings - Type-safe config management with validation
  - platformdirs - Cross-platform config directory paths (~/.fus on Unix, AppData on Windows)

## Setup

```bash
# Activate virtual environment (Windows Git Bash)
source .venv/Scripts/activate

# Install dependencies
poetry install
```

## Running CLIs

### From Anywhere (Recommended)

Add the `scripts/` directory to your system PATH. Then you can run CLIs from any directory:

```bash
ado config set --project MyProject
```

The scripts automatically activate the venv and handle relative paths correctly.

### From Project Directory

Alternatively, run CLIs directly using Poetry:

```bash
poetry run python src/cli/<cli_name>.py [args]
```

## Project Structure

```
fus/
├── specs/                   # Feature specifications (speckit workflow)
│   └── <NNN>-<feature>/    # Design docs for specific feature
│       ├── spec.md         # Feature specification
│       ├── plan.md         # Implementation plan
│       └── ...             # Other design documents
├── scripts/                 # Wrapper scripts for running CLIs
│   └── <cli_name>.bat      # Windows batch script (add this directory to PATH)
├── src/                     # Source code
│   ├── cli/                # CLI entry points
│   │   ├── __init__.py
│   │   └── <cli_name>.py   # CLI entry point (e.g., ado.py)
│   └── common/             # Shared modules used by multiple CLIs
│       ├── __init__.py
│       └── ...             # Common utilities, helpers, etc.
├── tests/                   # Integration tests
│   ├── common/             # Tests for common modules
│   │   └── test_*.py
│   └── <cli_name>/         # Tests for specific CLI
│       └── test_*.py       # Test files
├── pyproject.toml          # Poetry configuration
├── CLAUDE.md               # Development guidelines for Claude Code
└── README.md               # This file
```

## Development Workflow

This project follows a **document-first, test-driven development** approach using the speckit workflow:

1. **Specification Phase**: Create feature specification in `specs/<NNN>-<feature>/spec.md` using `/speckit.specify`
2. **Clarification Phase**: Resolve ambiguities using `/speckit.clarify`
3. **Planning Phase**: Create implementation plan using `/speckit.plan`
4. **Task Generation**: Generate implementation tasks using `/speckit.tasks`
5. **Test-Driven Development**: Create integration tests in `tests/<cli_name>/` based on the design
6. **Implementation**: Implement the CLI in `src/cli/<cli_name>.py` to make tests pass

See [CLAUDE.md](CLAUDE.md) for detailed development guidelines.

## Adding a New CLI

1. Create feature specification: `/speckit.specify "description of your CLI"`
2. Complete speckit workflow: `/speckit.clarify` → `/speckit.plan` → `/speckit.tasks`
3. Create CLI entry point: `src/cli/<cli_name>.py`
4. Create test directory: `tests/<cli_name>/`
5. Follow the TDD workflow
