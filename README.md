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

The workflow runs on pushes to all branches, generates a report, and opens a pull request only after the `doc-sync-pr-approval` environment gate is approved. Configure that GitHub environment with required reviewers before enabling the workflow; without required reviewers the environment is not a human gate. On merge of a generated `docs-sync/` PR, the workflow publishes the Jira pages to Confluence.

Add the `ATLASSIAN_API_TOKEN` repository secret. Allow GitHub Actions to create pull requests and grant the workflow the permissions declared in the YAML. No token is stored in this repository.

## Current stage

Requirements, architecture, and design review are approved. Implementation is in progress; pull requests and merges remain subject to the configured human approval gate.
