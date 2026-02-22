# Research: Refactor Config Commands

**Feature**: Refactor Config Commands to Subcommand Level
**Date**: 2026-02-22
**Status**: Complete

## Technical Decisions

### Command Structure Pattern

**Decision**: Use Typer subcommands (e.g., `ado repo config`) rather than nested options

**Rationale**:
- Consistent with existing CLI patterns (ado repo list, ado build list, etc.)
- Provides dedicated help for each domain (`ado repo config --help`)
- Clear separation of concerns
- Easier to discover options via command help

### Backward Compatibility

**Decision**: Show helpful error messages instead of silently accepting old options

**Rationale**:
- Users may have scripts/documentation using old syntax
- Clear error messages guide users to the new syntax
- Config file format unchanged - no data migration needed
- Explicit is better than implicit (Python zen)

### Code Reuse

**Decision**: Reuse existing Config classes and validation logic

**Rationale**:
- No duplication of validation logic
- Consistent behavior across all config commands
- Minimal code changes (only CLI layer)
- Existing tests continue to validate behavior

## Dependencies

No new dependencies required. This is a pure refactoring of existing Typer command structure.

## References

- Typer subcommand documentation: https://typer.tiangolo.com/tutorial/subcommands/
