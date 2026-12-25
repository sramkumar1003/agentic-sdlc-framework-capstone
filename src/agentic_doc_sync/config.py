import os
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

import tomllib


@dataclass(frozen=True)
class AtlassianConfig:
    base_url: str
    email: str
    api_token: str
    jira_project_key: str
    confluence_space_key: str
    jira_label: str = "copilot_story"

    @classmethod
    def from_environment(cls, config_path: str | Path = "doc-sync.toml") -> "AtlassianConfig":
        path = Path(config_path)
        try:
            with path.open("rb") as config_file:
                file_config = tomllib.load(config_file)
        except FileNotFoundError:
            file_config = {}
        except tomllib.TOMLDecodeError as exc:
            raise ValueError(f"Invalid TOML configuration in {path}") from exc

        atlassian = file_config.get("atlassian", {})
        project = file_config.get("jira", {})
        confluence = file_config.get("confluence", {})
        if not all(isinstance(section, dict) for section in (atlassian, project, confluence)):
            raise ValueError("Configuration sections must be TOML tables")

        configured = {
            "ATLASSIAN_BASE_URL": atlassian.get("base_url"),
            "ATLASSIAN_EMAIL": atlassian.get("email"),
            "ATLASSIAN_API_TOKEN": os.getenv("ATLASSIAN_API_TOKEN"),
            "JIRA_PROJECT_KEY": project.get("project_key"),
            "JIRA_LABEL": project.get("label", "copilot_story"),
            "CONFLUENCE_SPACE_KEY": confluence.get("space_key"),
        }
        values = {
            name: os.getenv(name) or configured[name]
            for name in (
                "ATLASSIAN_BASE_URL",
                "ATLASSIAN_EMAIL",
                "ATLASSIAN_API_TOKEN",
                "JIRA_PROJECT_KEY",
                "JIRA_LABEL",
                "CONFLUENCE_SPACE_KEY",
            )
        }
        missing = sorted(
            name for name, value in values.items()
            if name != "JIRA_LABEL" and (not isinstance(value, str) or not value.strip())
        )
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

        base_url = values["ATLASSIAN_BASE_URL"].rstrip("/")
        parsed_url = urlsplit(base_url)
        if (
            parsed_url.scheme != "https"
            or not parsed_url.netloc
            or parsed_url.path
            or parsed_url.query
            or parsed_url.fragment
            or parsed_url.username
            or parsed_url.password
        ):
            raise ValueError("ATLASSIAN_BASE_URL must be an HTTPS origin without a path")
        if re.fullmatch(r"[A-Z][A-Z0-9_]*", values["JIRA_PROJECT_KEY"]) is None:
            raise ValueError("JIRA_PROJECT_KEY must be a Jira project key")
        if re.fullmatch(r"[A-Za-z0-9_-]+", values["JIRA_LABEL"]) is None:
            raise ValueError("JIRA_LABEL may contain only letters, numbers, underscores, and hyphens")
        if re.fullmatch(r"[A-Za-z0-9~_-]+", values["CONFLUENCE_SPACE_KEY"]) is None:
            raise ValueError("CONFLUENCE_SPACE_KEY contains unsupported characters")
        return cls(
            base_url=base_url,
            email=values["ATLASSIAN_EMAIL"],
            api_token=values["ATLASSIAN_API_TOKEN"],
            jira_project_key=values["JIRA_PROJECT_KEY"],
            confluence_space_key=values["CONFLUENCE_SPACE_KEY"],
            jira_label=values["JIRA_LABEL"],
        )
