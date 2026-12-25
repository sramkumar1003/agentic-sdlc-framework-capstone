from dataclasses import dataclass
from typing import Protocol

from .connectors import AtlassianApiError, ConfluenceConnector, JiraConnector
from .models import ConfluencePage, JiraIssue
from .rendering import ManagedSectionError, render_traceability_report


class JiraIssueSource(Protocol):
    def list_project_issues(self) -> list[JiraIssue]: ...


class ConfluencePageSink(Protocol):
    def upsert_issue_page(self, issue: JiraIssue) -> ConfluencePage: ...


@dataclass(frozen=True)
class ProjectSyncResult:
    issue_count: int
    synced_issue_keys: tuple[str, ...]
    traceability_report: str


class ProjectSyncError(RuntimeError):
    def __init__(self, issue_key: str, completed_issue_keys: tuple[str, ...]) -> None:
        completed = ", ".join(completed_issue_keys) if completed_issue_keys else "none"
        super().__init__(
            f"Synchronization failed for {issue_key}; completed issues before failure: {completed}"
        )
        self.issue_key = issue_key
        self.completed_issue_keys = completed_issue_keys


def sync_project(
    jira: JiraIssueSource | JiraConnector,
    confluence: ConfluencePageSink | ConfluenceConnector,
) -> ProjectSyncResult:
    issues = jira.list_project_issues()
    completed: list[str] = []
    for issue in issues:
        try:
            confluence.upsert_issue_page(issue)
        except (AtlassianApiError, ManagedSectionError) as exc:
            raise ProjectSyncError(issue.key, tuple(completed)) from exc
        completed.append(issue.key)

    return ProjectSyncResult(
        issue_count=len(issues),
        synced_issue_keys=tuple(completed),
        traceability_report=render_traceability_report(issues),
    )


def generate_project_report(
    jira: JiraIssueSource | JiraConnector,
) -> tuple[list[JiraIssue], str]:
    issues = jira.list_project_issues()
    return issues, render_traceability_report(issues)
