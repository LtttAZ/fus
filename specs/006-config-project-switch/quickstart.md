# Quickstart: ADO Config Project Switch

**Feature**: 006-config-project-switch

## Overview

Manage multiple Azure DevOps projects and quickly switch between them using simple CLI commands.

## Installation

No additional installation needed. These commands are part of the standard `ado` CLI.

## Basic Usage

### View Current Project

```bash
ado project
```

Output:
```
Current project: MyProject
```

### Add Projects to Your List

```bash
# Add projects you work with frequently
ado project add ProjectA
ado project add ProjectB
ado project add ProjectC
```

### List All Projects

```bash
ado project list
```

Output:
```
Configured projects:
  1. ProjectA (active)
  2. ProjectB
  3. ProjectC
```

### Switch Between Projects

```bash
ado project switch
```

Interactive prompt:
```
Select a project to switch to:

  1. ProjectA (current)
  2. ProjectB
  3. ProjectC

Enter number (or press Enter to cancel): 2

Switched to project: ProjectB
```

### Remove a Project

```bash
ado project remove ProjectB
```

Output:
```
Removed project 'ProjectB' from the list.
```

## Typical Workflow

1. **Initial Setup**: Add your frequently-used projects
   ```bash
   ado project add WebApp
   ado project add MobileApp
   ado project add BackendAPI
   ```

2. **Daily Use**: Switch to the project you're working on
   ```bash
   ado project switch
   # Select project number
   ```

3. **Check Context**: Quickly see which project is active
   ```bash
   ado project
   ```

## Tips

- The active project (`ado config list` shows it) is what's used by other `ado` commands
- Projects in your switch list don't need to match the active project - they're independent
- You can add projects that don't exist yet; validation happens when ADO commands run
- The switch list is stored in the SQLite database (`~/.fus/ado.db`), separate from the active project config
