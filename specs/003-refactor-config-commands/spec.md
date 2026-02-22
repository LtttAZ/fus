# Feature Specification: Refactor Config Commands to Subcommand Level

**Feature Branch**: `003-refactor-config-commands`
**Created**: 2026-02-22
**Status**: Draft
**Input**: User description: "`ado config` is too large. I need to move the config command down a level. `ado config` will only manage project,org,server. add `ado repo config` to manage repo related config. e.g. `ado repo config --columns=<columns>`. similiarly `ado build config` `ado wiql config` . change the cli but do not change the structure of the config file."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Simplified Global Config (Priority: P1)

As a developer, I want the `ado config` command to only handle global connection settings (org, project, server) so that I don't have to navigate through numerous options when configuring basic ADO connectivity.

**Why this priority**: The current `ado config set` command has too many options mixing global and domain-specific settings. Separating these concerns makes the CLI more intuitive - global settings are managed at the top level while domain-specific settings are managed within their respective command groups.

**Independent Test**: Can be tested by running `ado config set --org <org>` and verifying only project/org/server options are accepted. Other options should show an error suggesting the appropriate subcommand.

**Acceptance Scenarios**:

1. **Given** I want to set my organization, **When** I run `ado config set --org myorg`, **Then** the organization is saved to the config file
2. **Given** I try to set repo columns via global config, **When** I run `ado config set --repo.columns id,name`, **Then** I receive an error message directing me to use `ado repo config` instead
3. **Given** I view the help for config set, **When** I run `ado config set --help`, **Then** only --project, --org, and --server options are listed

---

### User Story 2 - Repository-Specific Config (Priority: P2)

As a developer, I want to configure repository display settings via `ado repo config` so that repository-related configuration is logically grouped with repository commands.

**Why this priority**: Repository settings (columns, column names, open behavior) are naturally related to repository operations. Co-locating the config command with repo commands follows the principle of proximity - users think about these settings when working with repos.

**Independent Test**: Can be tested by running `ado repo config --columns id,name` and verifying the settings are saved to the config file under the `repo:` section.

**Acceptance Scenarios**:

1. **Given** I want to change repo list columns, **When** I run `ado repo config --columns id,name,web_url`, **Then** the repo columns are updated in the config file
2. **Given** I want to disable automatic open prompt, **When** I run `ado repo config --open false`, **Then** the repo.open setting is set to false
3. **Given** I view repo config help, **When** I run `ado repo config --help`, **Then** I see options for --columns, --column-names, and --open

---

### User Story 3 - Build-Specific Config (Priority: P3)

As a developer, I want to configure build display settings via `ado build config` so that build-related configuration is grouped with build commands.

**Why this priority**: Build settings (columns, column names, open behavior, default top) are naturally related to build operations. Users working with builds should find configuration in the same command group.

**Independent Test**: Can be tested by running `ado build config --top 25` and verifying the setting is saved to config file under the `build:` section.

**Acceptance Scenarios**:

1. **Given** I want to change the default build limit, **When** I run `ado build config --top 25`, **Then** the build.top setting is updated in the config file
2. **Given** I want to customize build columns, **When** I run `ado build config --columns id,build_number,status`, **Then** the build columns are updated
3. **Given** I view build config help, **When** I run `ado build config --help`, **Then** I see options for --columns, --column-names, --open, and --top

---

### User Story 4 - WIQL-Specific Config (Priority: P4)

As a developer, I want to configure WIQL query display settings via `ado wiql config` so that WIQL-related configuration is grouped with WIQL commands.

**Why this priority**: WIQL settings (columns, column names, open behavior, default top) are naturally related to WIQL query operations. Users executing queries should find configuration in the same command group.

**Independent Test**: Can be tested by running `ado wiql config --top 100` and verifying the setting is saved to config file under the `wiql:` section.

**Acceptance Scenarios**:

1. **Given** I want to change the default WIQL result limit, **When** I run `ado wiql config --top 100`, **Then** the wiql.top setting is updated in the config file
2. **Given** I want to customize WIQL columns, **When** I run `ado wiql config --columns id,title,state`, **Then** the wiql columns are updated
3. **Given** I view wiql config help, **When** I run `ado wiql config --help`, **Then** I see options for --columns, --column-names, --open, and --top

---

### Edge Cases

- What happens when a user tries to use the old `--repo.columns` style with `ado config set`? The CLI should show a clear error message directing them to `ado repo config`
- How are validation errors handled? Each subcommand config should validate its own options (e.g., --top must be positive integer)
- What if the config file doesn't exist when running a subcommand config? It should be created with defaults first, then updated
- Are column counts validated against column-names counts? Yes, each config command should validate the pair matches

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The `ado config set` command MUST only accept --project, --org, and --server options
- **FR-002**: The `ado config set` command MUST reject repo, build, and wiql specific options with a helpful error message directing users to the appropriate subcommand
- **FR-003**: The system MUST provide `ado repo config` command with --columns, --column-names, and --open options
- **FR-004**: The system MUST provide `ado build config` command with --columns, --column-names, --open, and --top options
- **FR-005**: The system MUST provide `ado wiql config` command with --columns, --column-names, --open, and --top options
- **FR-006**: All config subcommands MUST write to the same config file structure (ado.yaml) as the global config command
- **FR-007**: The `ado repo config` command MUST validate that the number of --columns matches --column-names if both are provided
- **FR-008**: The `ado build config` and `ado wiql config` commands MUST validate that --top is a positive integer
- **FR-009**: All config subcommands MUST create the config file with defaults if it doesn't exist
- **FR-010**: All config subcommands MUST preserve existing config values not being modified

### Key Entities

- **Global Config**: Organization, project, and server connection settings managed via `ado config`
- **Repo Config**: Display settings for repository operations (columns, column-names, open)
- **Build Config**: Display settings for build operations (columns, column-names, open, top)
- **WIQL Config**: Display settings for WIQL query operations (columns, column-names, open, top)
- **Config File**: The ado.yaml file structure remains unchanged, only the CLI interface changes

## Assumptions

- Users are already familiar with the existing config file structure
- The underlying ado.yaml format remains identical - no migration needed
- Validation rules for each setting remain the same (e.g., top must be positive integer)
- Default values for all settings remain unchanged

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can discover config options more easily via command-specific help (e.g., `ado repo config --help`)
- **SC-002**: Error messages clearly direct users to the correct config command when they use the wrong one
- **SC-003**: All existing config file values continue to work without migration
- **SC-004**: Config changes via subcommands are immediately reflected in the ado.yaml file
- **SC-005**: Users can complete config tasks with fewer command-line mistakes due to clearer separation of concerns
