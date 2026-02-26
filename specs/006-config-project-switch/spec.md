# Feature Specification: ADO Config Project Switch

**Feature Branch**: `006-config-project-switch`
**Created**: 2026-02-25
**Status**: Draft
**Input**: User description: "User should be able to switch project in ado config. switch is different than change. switch means user can select project from a list. This list should be from ado config yaml. User can change the list by adding and remove options using cli"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Interactive Project Switching (Priority: P1)

As a developer working across multiple Azure DevOps projects, I want to quickly switch between my frequently-used projects using an interactive selector, so I don't have to remember and type project names manually.

**Why this priority**: This is the core value proposition of the feature - making project switching faster and less error-prone than typing project names. It reduces friction for users who work across multiple teams or repositories.

**Independent Test**: Can be fully tested by running `ado project switch` and verifying a numbered list appears with configured projects, and typing a number updates the active project.

**Acceptance Scenarios**:

1. **Given** the user has configured a list of projects in their ado config, **When** they run `ado project switch`, **Then** a numbered list is displayed showing all available projects with the current active project marked
2. **Given** the numbered project list is displayed, **When** the user types a number and presses Enter, **Then** that project becomes the active project in the config and a confirmation message is shown
3. **Given** the user runs `ado project switch` with no projects configured, **Then** a helpful message is displayed explaining how to add projects first
4. **Given** the numbered list is displayed, **When** the user enters an invalid number (not in the list), **Then** an error message is shown and the active project remains unchanged

---

### User Story 2 - Manage Project List (Priority: P1)

As a developer, I want to add and remove projects from my switchable list via CLI commands, so I can maintain my list of frequently-used projects without editing the config file manually.

**Why this priority**: The project list is a prerequisite for the switching feature. Without the ability to manage this list, the switch command would have nothing to display. This is equally important to the core functionality.

**Independent Test**: Can be fully tested by running `ado project add <name>` and `ado project remove <name>` and verifying the projects list in the database is updated correctly.

**Acceptance Scenarios**:

1. **Given** the user wants to add a project, **When** they run `ado project add <project-name>`, **Then** the project is added to the projects list in the config
2. **Given** the user tries to add a duplicate project, **When** they run `ado project add <existing-project>`, **Then** a message is displayed indicating the project is already in the list
3. **Given** the user wants to remove a project, **When** they run `ado project remove <project-name>`, **Then** the project is removed from the projects list
4. **Given** the user tries to remove a non-existent project, **When** they run `ado project remove <unknown-project>`, **Then** a message is displayed indicating the project was not found
5. **Given** the user wants to see their project list, **When** they run `ado project list`, **Then** all configured projects are displayed with the active project marked

---

### User Story 3 - View Current Project (Priority: P2)

As a developer, I want to quickly see which project is currently active, so I know which Azure DevOps context I'm working in.

**Why this priority**: This is a convenience feature that complements the switching functionality. While useful, users can already determine the active project from other commands, so this is secondary priority.

**Independent Test**: Can be fully tested by running `ado project` and verifying the current active project name is displayed.

**Acceptance Scenarios**:

1. **Given** a project is configured as active, **When** the user runs `ado project`, **Then** the name of the active project is displayed
2. **Given** no project is configured, **When** the user runs `ado project`, **Then** a message indicating no project is set is displayed

---

### Edge Cases

- What happens when the user removes the currently active project from the list? The active project should remain set but may not be in the switchable list
- What happens when adding a project with the same name as the current project property? The projects list is separate from the current project - they can overlap
- How does the system handle empty project list when switching? Display a helpful message with instructions on how to add projects
- What happens if the projects list contains duplicates in the config file? The switch command should deduplicate when displaying
- How does the system handle invalid input during switch (e.g., typing "abc" or a number not in the list)? Display an error message and abort without changing the active project

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST store a list of project names in the SQLite database (`~/.fus/ado.db`) in a `projects` table
- **FR-002**: Users MUST be able to add a project to the list using `ado project add <project-name>`
- **FR-003**: Users MUST be able to remove a project from the list using `ado project remove <project-name>`
- **FR-004**: Users MUST be able to view the project list using `ado project list`
- **FR-005**: Users MUST be able to interactively switch the active project using `ado project switch`
- **FR-006**: The `switch` command MUST display all projects from the list with the current active project indicated
- **FR-007**: When switching projects, the selected project MUST become the active project (updating the `project` config value)
- **FR-008**: Adding a duplicate project MUST display a warning without modifying the config
- **FR-009**: Removing a non-existent project MUST display a "not found" message
- **FR-010**: The `project list` command MUST indicate which project is currently active

### Key Entities *(include if feature involves data)*

- **Projects List**: A list of project names stored in the SQLite database (`~/.fus/ado.db`) in the `projects` table. These are the projects available for switching.
- **Active Project**: The currently selected project stored in the `project` config key. This is what other ADO commands use as the default project.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can switch between projects in under 5 seconds (compared to manually typing project names)
- **SC-002**: 100% of project switch operations correctly update the active project config
- **SC-003**: Users can view their complete project list with a single command
- **SC-004**: Project list management commands (add/remove) provide immediate feedback about success/failure

## Assumptions

- The existing `project` config key will continue to store the active/single project value in the YAML config
- The projects list is stored in the SQLite database (`~/.fus/ado.db`) using Peewee ORM (same pattern as `ado_repo_db.py`)
- Interactive selection will use a numbered list format where users type the number corresponding to their choice
- The project list is for convenience/favorites - users can still use projects not in the list via direct commands

## Storage

- **Active project**: Stored in config file (`~/.fus/ado.yaml`) under `project` key
- **Projects list**: Stored in SQLite database (`~/.fus/ado.db`) in `projects` table, shared with repo cache

## Clarifications

### Session 2026-02-25

- **Q**: Interactive selection method for `ado config switch`? → **A**: Numbered list where user types the number to select (Option B). Cross-platform reliable, works in all terminals.
- **Q**: CLI command structure for project management? → **A**: Use `ado project` as the command group: `ado project switch` for interactive switching, `ado project add <project>` and `ado project remove <project>` for list management (positional argument), `ado project list` to view projects, and `ado project` to show current active project.
- **Q**: Where to store the projects list? → **A**: Store in SQLite database (`~/.fus/ado.db`) using Peewee ORM (same pattern as `ado_repo_db.py`), not in config file. Active project stays in config.
