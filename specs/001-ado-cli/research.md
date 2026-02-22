# Research: Azure DevOps CLI Automation

**Feature**: Azure DevOps CLI Automation
**Date**: 2026-02-22
**Status**: Complete

## Technical Decisions

### Browser Launch Mechanism

**Decision**: Use Python's `webbrowser` standard library module

**Rationale**:
- Cross-platform support (Windows, macOS, Linux) out of the box
- No external dependencies required
- Automatically detects and uses the default browser
- Handles all platform differences internally

**Alternatives considered**:
- `subprocess` to call platform-specific commands (`start`, `open`, `xdg-open`): More code, platform detection required
- External package like `browser-launcher`: Unnecessary dependency, `webbrowser` is sufficient

### Configuration Storage Format

**Decision**: YAML format with platformdirs for cross-platform paths

**Rationale**:
- Human-readable and editable by users if needed
- Supports comments (unlike JSON)
- No nested sections needed for simple key-value config
- platformdirs ensures correct location per OS:
  - Windows: `%LOCALAPPDATA%\fus\ado.yaml`
  - macOS: `~/Library/Application Support/fus/ado.yaml`
  - Linux: `~/.config/fus/ado.yaml` or `~/.local/share/fus/ado.yaml`

**Alternatives considered**:
- JSON: Less human-friendly for manual editing
- TOML: Good but YAML is more familiar to Python developers
- INI: Lacks nested structure support (not needed here anyway)

### Configuration Validation

**Decision**: Use pydantic-settings with a custom `AdoConfig` class

**Rationale**:
- Type-safe configuration access
- Centralized validation logic
- Property-based access allows default values and computed properties
- Clear error messages can be defined once and reused

**Pattern**:
```python
class AdoConfig:
    @property
    def org(self) -> str:
        value = self._data.get("org")
        if not value:
            typer.echo("Error: Organization not configured...")
            raise typer.Exit(code=1)
        return value
```

### Git Remote URL Parsing

**Decision**: Implement custom parser supporting HTTPS and SSH formats

**Rationale**:
- ADO URLs have consistent patterns that are straightforward to parse
- HTTPS: `https://dev.azure.com/{org}/_git/{repo}` or `https://dev.azure.com/{org}/{project}/_git/{repo}`
- SSH: `git@ssh.dev.azure.com:v3/{org}/{project}/{repo}`
- No external library needed for this specific use case

**Error handling**: Clear messages for unsupported formats

### CLI Framework

**Decision**: Typer (already established in project)

**Rationale**:
- Type hints for automatic validation
- Built-in help generation
- Easy testing with CliRunner
- Native support for command groups and aliases

### Testing Strategy

**Decision**: Integration tests using Typer's CliRunner

**Rationale**:
- Tests the complete command workflow
- Mocks external dependencies (git, browser, file system)
- Fast execution (no actual browser launching in tests)
- Aligned with constitution TDD requirements

**Mock targets**:
- `subprocess.run` for git commands
- `webbrowser.open` for browser launching
- `builtins.open` for config file operations

## Dependencies to Add

Per constitution Technology Standards, the following are already available:
- ✅ Typer (CLI framework)
- ✅ pydantic-settings (config validation)
- ✅ platformdirs (config paths)
- ✅ PyYAML (config format)
- ✅ pytest (testing)

No new dependencies required.

## Open Questions Resolved

1. **Configuration scope**: Global per user (not per-repo) - clarified in spec
2. **Credential handling**: None - rely on existing browser session
3. **Multiple remotes**: Prefer "origin", allow `--remote` flag for others

## References

- [Typer Documentation](https://typer.tiangolo.com/)
- [platformdirs Documentation](https://platformdirs.readthedocs.io/)
- [pydantic-settings Documentation](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [Python webbrowser module](https://docs.python.org/3/library/webbrowser.html)
