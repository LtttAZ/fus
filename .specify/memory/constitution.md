<!--
================================================================================
SYNC IMPACT REPORT
================================================================================
Version Change: 1.0.0 → 1.1.0

Principles Modified: None

Sections Modified:
- Technology Standards (expanded with specific technical constraints)
  - Added: Storage preference (embedded database)
  - Added: Testing framework (pytest)
  - Added: Target platforms (Windows, macOS, Ubuntu, Red Hat)
  - Added: Project type (CLI)

Version Bump Rationale: MINOR - Material expansion of Technology Standards section
with specific technical constraints for storage, testing, and target platforms.
No breaking changes to existing principles.

Templates Requiring Updates:
✅ .specify/templates/plan-template.md - Technical Context section aligns with
   constitution Technology Standards (Python 3.13.2, pytest, CLI, cross-platform)

Follow-up TODOs: None - all placeholders populated.
================================================================================
-->

# fus Constitution

## Core Principles

### I. Document-First Development (NON-NEGOTIABLE)

All features MUST begin with written documentation before any implementation code.

**Non-Negotiable Rules:**
- Design documents MUST be written and approved before tests are created
- Command-specific design docs MUST be created for each first-level command group
- Documentation MUST include: requirements, behavior, interfaces, and examples
- No implementation code may be written until design is reviewed

**Rationale:** Writing documentation first forces clear thinking about requirements and interfaces. It prevents "code now, understand later" anti-patterns and creates a shared understanding between humans and AI agents. Documentation serves as the contract that tests verify and implementation fulfills.

### II. Test-Driven Development (TDD) (NON-NEGOTIABLE)

Tests MUST be written before implementation, following the Red-Green-Refactor cycle.

**Non-Negotiable Rules:**
- Tests MUST be written based on the approved design document
- Tests MUST fail before implementation begins
- User MUST approve tests before implementation proceeds
- All code MUST be covered by integration tests minimum; unit tests as needed
- Tests MUST mock external dependencies (file system, network, git, browser)

**Rationale:** TDD ensures code is testable by design, provides immediate feedback on correctness, and creates a safety net for refactoring. Writing tests first clarifies expected behavior and edge cases before implementation bias sets in. Integration tests verify end-to-end workflows that mirror actual usage.

### III. Single Responsibility

Every module, class, and function MUST have one clear, well-defined purpose.

**Non-Negotiable Rules:**
- CLI entry points MUST only define command structure; business logic belongs in common modules
- Each Python module MUST have a single, focused responsibility
- Configuration classes MUST centralize validation and error handling
- Functions SHOULD do one thing; if "and" appears in the name, split it

**Rationale:** Single responsibility makes code easier to understand, test, and maintain. It enables parallel development (different developers can work on different modules without conflict) and reduces merge conflicts. Clear boundaries between CLI structure and business logic allow the CLI to evolve independently from the underlying functionality.

### IV. Code Quality & Clarity

Code MUST be written for clarity first, optimized for performance only when necessary.

**Non-Negotiable Rules:**
- Variable and function names MUST clearly express intent
- Complex logic MUST include comments explaining the "why", not just the "what"
- Dead code MUST be removed; commented-out code is forbidden
- Prefer explicit over implicit; favor readability over cleverness
- Avoid over-engineering: solve the current problem, not hypothetical future problems

**Rationale:** Code is read far more often than it is written. Clear code reduces cognitive load for reviewers and future maintainers (both human and AI). Removing dead code eliminates confusion and reduces maintenance burden. Simplicity is achieved not by adding more code but by removing the unnecessary.

## Technology Standards

**Language**: Python 3.13.2 (strictly enforced, ==3.13.2)

**Project Type**: CLI application with cross-platform support

**Target Platforms**:
- Windows (Command Prompt, PowerShell, Git Bash)
- macOS (Bash/Zsh)
- Ubuntu (Linux)
- Red Hat Enterprise Linux (RHEL)

**Dependency Management**: Poetry
- All dependencies MUST be added via `poetry add`
- `poetry lock` MUST be run after any dependency changes
- pip install is forbidden for project dependencies

**CLI Framework**: Typer
- Modern CLI framework with type hints for validation
- Rich terminal output support
- Built-in testing support via CliRunner

**Storage**: Prefer embedded databases (SQLite, etc.) for local data persistence
- Embedded databases MUST be used for local-only data storage
- External database dependencies require explicit justification

**Testing**: pytest
- All tests MUST be written using pytest framework
- Use Typer's CliRunner for CLI integration tests
- Tests MUST be organized by command groups

**Configuration**: pydantic-settings + platformdirs + PyYAML
- Type-safe configuration with validation
- Cross-platform config directory paths
- YAML format for human-readable config files

**Code Organization**:
- `src/cli/`: CLI entry points (command definitions only)
- `src/common/`: Business logic, config classes, reusable functions
- Tests mirror source structure in `tests/`

## Development Workflow

### Phase 1: Design
1. Create feature specification using speckit workflow (`/speckit.specify`)
2. Define requirements, behavior, interfaces, and examples
3. Get approval before proceeding

### Phase 2: Test
1. Create integration tests based on design document
2. Organize tests by command groups: `tests/<cli>/test_<command>_<subcommand>.py`
3. Mock external dependencies
4. Verify tests FAIL before implementation
5. Get user approval on test coverage

### Phase 3: Implement
1. Implement code to make tests pass
2. Keep CLI code minimal; delegate to common modules
3. Use configuration classes for validated config access
4. Run `poetry lock` if dependencies changed

### Phase 4: Documentation Update
1. Review design documents against implementation
2. Update outdated command syntax, class names, function locations
3. Remove contradictions between design and code
4. Cross-reference related documents

### Phase 5: Commit
1. Stage code, tests, and documentation updates together
2. Follow commit message conventions
3. Commit `pyproject.toml` and `poetry.lock` together if changed

## Governance

**Hierarchy**: This constitution supersedes all other practices, guides, and conventions.

**Amendment Process**:
- Constitution changes require explicit user approval
- Version MUST increment according to semantic versioning:
  - MAJOR: Backward incompatible principle removals or redefinitions
  - MINOR: New principle/section added or materially expanded guidance
  - PATCH: Clarifications, wording fixes, non-semantic refinements
- All amendments MUST update the Sync Impact Report

**Compliance Verification**:
- All PRs/reviews MUST verify compliance with these principles
- Complexity MUST be justified with reference to constitution principles
- Design documents MUST be checked for constitution alignment

**Versioning Policy**: Changes to principles require version bump and changelog entry. Clarifications and typo fixes are PATCH level. New principles or substantial expansions are MINOR level. Removal or redefinition of existing principles is MAJOR level.

---

**Version**: 1.1.0 | **Ratified**: 2026-02-22 | **Last Amended**: 2026-02-22
