from pathlib import Path

import pytest

from agentic_doc_sync.config import AtlassianConfig


def test_from_environment_loads_explicit_configuration(monkeypatch):
    monkeypatch.setenv("ATLASSIAN_BASE_URL", "https://example.atlassian.net/")
    monkeypatch.setenv("ATLASSIAN_EMAIL", "bot@example.com")
    monkeypatch.setenv("ATLASSIAN_API_TOKEN", "test-token")
    monkeypatch.setenv("JIRA_PROJECT_KEY", "CS")
    monkeypatch.setenv("CONFLUENCE_SPACE_KEY", "~123")

    config = AtlassianConfig.from_environment()

    assert config.base_url == "https://example.atlassian.net"
    assert config.jira_project_key == "CS"
    assert config.confluence_space_key == "~123"


def test_missing_configuration_is_explicit(monkeypatch):
    for name in (
        "ATLASSIAN_BASE_URL",
        "ATLASSIAN_EMAIL",
        "ATLASSIAN_API_TOKEN",
        "JIRA_PROJECT_KEY",
        "CONFLUENCE_SPACE_KEY",
    ):
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(ValueError, match="Missing required environment variables"):
        AtlassianConfig.from_environment()


def test_repository_toml_supplies_non_secret_configuration(monkeypatch):
    monkeypatch.setenv("ATLASSIAN_API_TOKEN", "local-test-token")
    for name in (
        "ATLASSIAN_BASE_URL",
        "ATLASSIAN_EMAIL",
        "JIRA_PROJECT_KEY",
        "JIRA_LABEL",
        "CONFLUENCE_SPACE_KEY",
    ):
        monkeypatch.delenv(name, raising=False)

    config_path = Path(__file__).parents[1] / "doc-sync.toml"
    config = AtlassianConfig.from_environment(config_path)

    assert config.base_url == "https://epam-team-sckb9y2d.atlassian.net"
    assert config.jira_project_key == "CS"
    assert config.jira_label == "copilot_story"
    assert config.confluence_space_key.startswith("~")
    assert config.api_token == "local-test-token"


def test_invalid_label_override_is_rejected(monkeypatch):
    monkeypatch.setenv("ATLASSIAN_API_TOKEN", "local-test-token")
    monkeypatch.setenv("JIRA_LABEL", 'unsafe" OR project is not EMPTY')

    config_path = Path(__file__).parents[1] / "doc-sync.toml"
    with pytest.raises(ValueError, match="JIRA_LABEL"):
        AtlassianConfig.from_environment(config_path)


def test_base_url_must_be_https_origin(monkeypatch):
    monkeypatch.setenv("ATLASSIAN_API_TOKEN", "local-test-token")
    monkeypatch.setenv("ATLASSIAN_BASE_URL", "https://example.atlassian.net/path")

    config_path = Path(__file__).parents[1] / "doc-sync.toml"
    with pytest.raises(ValueError, match="HTTPS origin"):
        AtlassianConfig.from_environment(config_path)
