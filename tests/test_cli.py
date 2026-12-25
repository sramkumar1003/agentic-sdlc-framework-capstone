from agentic_doc_sync import cli
from agentic_doc_sync.config import AtlassianConfig
from agentic_doc_sync.models import JiraIssue


class FakeJira:
    def __init__(self, _config):
        pass

    def list_project_issues(self):
        return [JiraIssue(key="CS-1", fields={"summary": "Sample"})]


def test_render_command_writes_report_without_confluence_access(tmp_path, monkeypatch):
    config = AtlassianConfig(
        base_url="https://example.atlassian.net",
        email="bot@example.com",
        api_token="test-token",
        jira_project_key="CS",
        confluence_space_key="~123",
    )
    monkeypatch.setattr(
        cli.AtlassianConfig,
        "from_environment",
        lambda _path: config,
    )
    monkeypatch.setattr(cli, "JiraConnector", FakeJira)
    output = tmp_path / "nested" / "report.md"

    exit_code = cli.main(["render", "--output", str(output)])

    assert exit_code == 0
    assert "CS-1" in output.read_text(encoding="utf-8")
    assert not output.with_name(output.name + ".tmp").exists()
