import pytest

from agentic_doc_sync.connectors import AtlassianApiError
from agentic_doc_sync.models import ConfluencePage, JiraIssue
from agentic_doc_sync.sync import ProjectSyncError, sync_project


class FakeJira:
    def __init__(self, issues):
        self.issues = issues

    def list_project_issues(self):
        return self.issues


class FakeConfluence:
    def __init__(self, fail_on_key=None):
        self.fail_on_key = fail_on_key
        self.synced = []

    def upsert_issue_page(self, issue):
        if issue.key == self.fail_on_key:
            raise AtlassianApiError("Confluence API request failed")
        self.synced.append(issue.key)
        return ConfluencePage(
            id=issue.key,
            title=issue.key,
            body="",
            version=1,
        )


def test_sync_project_returns_deterministic_report_for_empty_project():
    confluence = FakeConfluence()

    result = sync_project(FakeJira([]), confluence)

    assert result.issue_count == 0
    assert result.synced_issue_keys == ()
    assert "Jira Requirement Traceability Report" in result.traceability_report
    assert confluence.synced == []


def test_sync_project_reports_completed_issues_when_api_fails():
    issues = [
        JiraIssue(key="CS-1", fields={"summary": "First"}),
        JiraIssue(key="CS-2", fields={"summary": "Second"}),
    ]
    confluence = FakeConfluence(fail_on_key="CS-2")

    with pytest.raises(ProjectSyncError, match="completed issues before failure: CS-1") as error:
        sync_project(FakeJira(issues), confluence)

    assert error.value.issue_key == "CS-2"
    assert error.value.completed_issue_keys == ("CS-1",)
    assert confluence.synced == ["CS-1"]
