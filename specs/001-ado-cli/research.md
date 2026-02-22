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

### Azure DevOps API Client

**Decision**: Use Microsoft's official `azure-devops` Python SDK

**Rationale**:
- Official Microsoft SDK (https://github.com/microsoft/azure-devops-python-api)
- Handles authentication, connection management, API versioning
- Returns strongly-typed model objects
- Version 7.x supports API version 7.0+

**Authentication**: BasicAuthentication with empty username and PAT as password

**Key Components**:
- `azure.devops.connection.Connection` - Connection management
- `azure.devops.v7_0.git.git_client.GitClient` - Git operations
- `azure.devops.v7_0.build.build_client.BuildClient` - Build operations

### Table Output

**Decision**: Use `rich` library for formatted table output

**Rationale**:
- Rich tables with customizable columns
- Auto-sizing and text wrapping control
- Console width handling (Console(width=200))
- Interactive prompts support
- Already used in existing project

**Usage Pattern**:
```python
from rich.console import Console
from rich.table import Table

console = Console(width=200)
table = Table(show_header=True)
table.add_column("#", no_wrap=True)
table.add_column("Name", no_wrap=True)
```

### Repository Cache

**Decision**: Use SQLite for local repository cache

**Rationale**:
- Lightweight, no separate server needed
- Standard library support (`sqlite3`)
- Perfect for local name-to-ID lookups
- Faster than repeated API calls
- Simple schema: id, name, project, org, updated_at

**Storage Location**: Platform-specific data directory via platformdirs
- Windows: `%LOCALAPPDATA%\fus\ado.db`
- macOS: `~/Library/Application Support/fus/ado.db`
- Linux: `~/.local/share/fus/ado.db`

### Personal Access Token (PAT) Storage

**Decision**: Read PAT from `ADO_PAT` environment variable

**Rationale**:
- Security: Prevents accidental commit of credentials
- Standard practice for API tokens and CLI tools
- Easy to rotate without changing config files
- Different PATs can be used per shell/environment
- Required scopes can be documented (Code: Read for repos, Build: Read for builds)

**NOT stored in config file** - only environment variable

### Pattern Filtering

**Decision**: Use Python's `fnmatch` standard library module

**Rationale**:
- Standard library (no external dependency)
- Supports glob patterns: `*`, `?`, `[seq]`, `[!seq]`
- Client-side filtering after API fetch
- Simple and well-understood pattern syntax

## Dependencies to Add

Per constitution Technology Standards, the following are already available:
- ✅ Typer (CLI framework)
- ✅ pydantic-settings (config validation)
- ✅ platformdirs (config paths)
- ✅ PyYAML (config format)
- ✅ pytest (testing)

**New dependencies to add**:
- `azure-devops` - Microsoft Azure DevOps Python SDK
- `rich` - Rich text and beautiful formatting in the terminal

## Open Questions Resolved

1. **Configuration scope**: Global per user (not per-repo) - clarified in spec
2. **Credential handling**: PAT via ADO_PAT environment variable (not config file)
3. **Multiple remotes**: Prefer "origin", allow `--remote` flag for others
4. **API authentication**: Use azure-devops SDK with BasicAuthentication
5. **Table output**: Use Rich library for formatted tables
6. **Repository name lookup**: SQLite cache populated by `repo list`, used by `build list`

## References

**CLI Framework**:
- [Typer Documentation](https://typer.tiangolo.com/)

**Configuration**:
- [platformdirs Documentation](https://platformdirs.readthedocs.io/)
- [pydantic-settings Documentation](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)

**Azure DevOps**:
- [Azure DevOps Python API (GitHub)](https://github.com/microsoft/azure-devops-python-api)
- [Azure DevOps REST API](https://learn.microsoft.com/en-us/rest/api/azure/devops/)

**Output Formatting**:
- [Rich Documentation](https://rich.readthedocs.io/)
- [Python fnmatch module](https://docs.python.org/3/library/fnmatch.html)

**Standard Library**:
- [Python webbrowser module](https://docs.python.org/3/library/webbrowser.html)
- [Python sqlite3 module](https://docs.python.org/3/library/sqlite3.html)
