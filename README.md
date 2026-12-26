# Agentic SDLC - Automated Documentation Sync

This repository contains a Python application that synchronizes Jira stories labeled `copilot_story` with managed Confluence sections and generates a Jira traceability report.

## Repository layout

- `docs/` - SDLC stage documents and traceability records
- `src/` - Application implementation
- `tests/` - Unit and integration tests
- `.github/agents/` - Custom Copilot agents
- `.github/prompts/` - Reusable Copilot prompt files
- `.github/instructions/` - Repository-wide and path-specific instructions
- `.github/skills/` - Reusable agent skills
- `.github/hooks/` - Deterministic validation hooks
- `examples/` - Sample configuration and fixtures
- `doc-sync.toml` - Non-secret Atlassian and project configuration
- `.github/workflows/doc-sync.yml` - Push-triggered report PR and post-merge Confluence publication

## Custom agents

- `requirements.agent.md` - Collaboratively discovers and records approved requirements
- `architect.agent.md` - Produces architecture proposals from approved requirements
- `implementation-planner.agent.md` - Converts approved architecture into dependency-ordered tasks
- `implementation.agent.md` - Implements approved, dependency-ordered plan tasks
- `verification.agent.md` - Runs tests and verifies behavior and documentation
- `reviewer.agent.md` - Reviews correctness, security, errors, tests, clarity, DRY, and dependencies
- `pr-coordinator.agent.md` - Prepares approved PR evidence and human-review checklists

## Run locally

Requires Python 3.11 or later. Store the Atlassian API token in the `ATLASSIAN_API_TOKEN` environment variable; do not put it in `doc-sync.toml` or commit it.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
python -m pytest -q
```

In PowerShell, set the token without echoing it to the terminal:

```powershell
$secureToken = Read-Host "Atlassian API token" -AsSecureString
$env:ATLASSIAN_API_TOKEN = [System.Net.NetworkCredential]::new("", $secureToken).Password
```

Generate the traceability report without changing Confluence pages:

```powershell
agentic-doc-sync render
```

Publish/update Confluence pages using the configured managed markers:

```powershell
agentic-doc-sync publish
```

The API token must have Jira browse and Confluence page read/create/update permissions for the configured project and space.

## GitHub Actions setup

The workflow runs on pushes to all branches, generates a report, and automatically opens a pull request on a unique `feature/docs-sync-<run-id>-<attempt>` branch when the report changes. No environment approval is required to create the report PR; human review and merge are still required before the workflow publishes Jira pages to Confluence.

Add the `ATLASSIAN_API_TOKEN` repository secret. Allow GitHub Actions to create pull requests and grant the workflow the permissions declared in the YAML. No token is stored in this repository.

## Current stage

Requirements, architecture, and design review are approved. Implementation is in progress; report pull requests are created automatically when generated output changes, and human review is required before merge.
