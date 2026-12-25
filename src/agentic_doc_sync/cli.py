import argparse
import os
import sys
from pathlib import Path

from .config import AtlassianConfig
from .connectors import AtlassianApiError, ConfluenceConnector, JiraConnector
from .sync import ProjectSyncError, generate_project_report, sync_project


def _write_report(path: Path, contents: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(path.name + ".tmp")
    temporary_path.write_text(contents, encoding="utf-8")
    os.replace(temporary_path, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agentic-doc-sync")
    parser.add_argument("--config", type=Path, default=Path("doc-sync.toml"))
    commands = parser.add_subparsers(dest="command", required=True)

    render_parser = commands.add_parser(
        "render",
        help="Generate the Jira traceability report without changing Confluence pages",
    )
    render_parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/generated/jira-traceability.md"),
    )
    commands.add_parser(
        "publish",
        help="Update Confluence pages using the approved managed-section markers",
    )

    args = parser.parse_args(argv)
    try:
        config = AtlassianConfig.from_environment(args.config)
        jira = JiraConnector(config)
        if args.command == "render":
            issues, report = generate_project_report(jira)
            _write_report(args.output, report)
            print(f"Generated traceability report for {len(issues)} issues: {args.output}")
            return 0

        result = sync_project(jira, ConfluenceConnector(config))
        print(f"Synchronized {result.issue_count} issues to Confluence.")
        return 0
    except (AtlassianApiError, ProjectSyncError, ValueError, OSError) as exc:
        print(f"Documentation sync failed: {exc}", file=sys.stderr)
        return 1
