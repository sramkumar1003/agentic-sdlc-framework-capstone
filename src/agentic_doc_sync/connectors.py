import base64
import json
import re
from time import sleep
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from .config import AtlassianConfig
from .models import ConfluencePage, JiraIssue
from .rendering import (
    ManagedSectionError,
    issue_values,
    merge_managed_section,
    render_issue_confluence_storage,
    wrap_managed_section,
)


HttpOpener = Callable[[Request], Any]
Sleeper = Callable[[float], None]
MAX_RETRIES = 3
MAX_ATTEMPTS = MAX_RETRIES + 1


def _request_json(
    config: AtlassianConfig,
    opener: HttpOpener,
    sleeper: Sleeper,
    service: str,
    method: str,
    path: str,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    token = f"{config.email}:{config.api_token}".encode("utf-8")
    headers = {
        "Accept": "application/json",
        "Authorization": "Basic " + base64.b64encode(token).decode("ascii"),
    }
    body = None
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    for attempt in range(MAX_ATTEMPTS):
        request = Request(
            f"{config.base_url}{path}",
            data=body,
            headers=headers,
            method=method,
        )
        try:
            with opener(request) as response:
                raw_body = response.read()
        except HTTPError as exc:
            retryable_status = exc.code in {408, 429} or 500 <= exc.code <= 599
            # Retrying POST could create duplicate Confluence pages after an ambiguous response.
            retryable = retryable_status and method in {"GET", "PUT"}
            if retryable and attempt < MAX_ATTEMPTS - 1:
                sleeper(0.5 * (2**attempt))
                continue
            raise AtlassianApiError(
                f"{service} API returned HTTP {exc.code} after {attempt + 1} attempt(s)"
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            if method in {"GET", "PUT"} and attempt < MAX_ATTEMPTS - 1:
                sleeper(0.5 * (2**attempt))
                continue
            raise AtlassianApiError(
                f"{service} API request failed after {attempt + 1} attempt(s)"
            ) from exc

        try:
            result = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AtlassianApiError(f"{service} API returned invalid JSON") from exc
        if not isinstance(result, dict):
            raise AtlassianApiError(f"{service} API returned an unexpected response shape")
        return result
    raise AtlassianApiError(f"{service} API request failed after {MAX_ATTEMPTS} attempts")


class AtlassianApiError(RuntimeError):
    pass


class JiraConnector:
    def __init__(
        self,
        config: AtlassianConfig,
        opener: HttpOpener | None = None,
        sleeper: Sleeper = sleep,
    ) -> None:
        self.config = config
        self.opener = opener or self._open
        self.sleeper = sleeper

    @staticmethod
    def _open(request: Request) -> Any:
        return urlopen(request, timeout=30)

    def _get(self, path: str) -> dict[str, Any]:
        return _request_json(
            self.config, self.opener, self.sleeper, "Jira", "GET", path
        )

    def list_project_issues(self) -> list[JiraIssue]:
        jql = (
            f'project = {self.config.jira_project_key} '
            f'AND labels = "{self.config.jira_label}"'
        )
        fields = (
            "summary,description,status,assignee,priority,fixVersions,"
            "comment,attachment,labels"
        )
        issues: list[JiraIssue] = []
        next_page_token: str | None = None
        seen_tokens: set[str] = set()
        while True:
            query = f"jql={quote(jql)}&fields={quote(fields)}&maxResults=100"
            if next_page_token is not None:
                query += f"&nextPageToken={quote(next_page_token)}"
            payload = self._get(f"/rest/api/3/search/jql?{query}")
            page_issues = payload.get("issues")
            if not isinstance(page_issues, list):
                raise AtlassianApiError("Jira search response did not contain an issues list")
            for item in page_issues:
                if not isinstance(item, dict):
                    raise AtlassianApiError("Jira search response contained an invalid issue record")
                key = item.get("key")
                issue_fields = item.get("fields")
                if not isinstance(key, str) or not isinstance(issue_fields, dict):
                    raise AtlassianApiError("Jira search response contained an incomplete issue record")
                issues.append(JiraIssue(key=key, fields=issue_fields))

            next_page_token = payload.get("nextPageToken")
            if next_page_token is None:
                break
            if not isinstance(next_page_token, str) or next_page_token in seen_tokens:
                raise AtlassianApiError("Jira search returned an invalid pagination token")
            seen_tokens.add(next_page_token)
        return issues


class ConfluenceConnector:
    def __init__(
        self,
        config: AtlassianConfig,
        opener: HttpOpener | None = None,
        sleeper: Sleeper = sleep,
    ) -> None:
        self.config = config
        self.opener = opener or self._open
        self.sleeper = sleeper

    @staticmethod
    def _open(request: Request) -> Any:
        return urlopen(request, timeout=30)

    def _request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        return _request_json(
            self.config, self.opener, self.sleeper, "Confluence", method, path, payload
        )

    def find_page_by_issue_key(self, issue_key: str) -> ConfluencePage | None:
        cql = (
            f'space="{self.config.confluence_space_key}" '
            f'text~"{issue_key}"'
        )
        payload = self._request(
            "GET",
            "/wiki/rest/api/content/search?"
            + "cql="
            + quote(cql)
            + "&expand=body.storage,version",
        )
        results = payload.get("results")
        if not isinstance(results, list):
            raise AtlassianApiError("Confluence search response did not contain a results list")
        issue_key_pattern = re.compile(rf"(?<![A-Z0-9]){re.escape(issue_key)}(?![A-Z0-9])")
        matching_pages: list[ConfluencePage] = []
        for item in results:
            if not isinstance(item, dict):
                raise AtlassianApiError("Confluence search response contained an invalid page record")
            title = item.get("title")
            if not isinstance(title, str):
                raise AtlassianApiError("Confluence search response contained a page without a title")
            if issue_key_pattern.search(title) is None:
                continue
            page_id = item.get("id")
            body_data = item.get("body")
            storage = body_data.get("storage") if isinstance(body_data, dict) else None
            body = storage.get("value") if isinstance(storage, dict) else None
            version_data = item.get("version")
            version = version_data.get("number") if isinstance(version_data, dict) else None
            if not isinstance(page_id, str) or not isinstance(version, int):
                raise AtlassianApiError(
                    f"Confluence search returned incomplete page metadata for {issue_key}"
                )
            matching_pages.append(
                ConfluencePage(
                    id=page_id,
                    title=title,
                    body=body if isinstance(body, str) else "",
                    version=version,
                )
            )
        if len(matching_pages) > 1:
            raise AtlassianApiError(f"Multiple Confluence pages match Jira issue {issue_key}")
        return matching_pages[0] if matching_pages else None

    def create_page(self, title: str, body: str) -> ConfluencePage:
        payload = {
            "type": "page",
            "title": title,
            "space": {"key": self.config.confluence_space_key},
            "body": {"storage": {"value": body, "representation": "storage"}},
        }
        item = self._request("POST", "/wiki/rest/api/content", payload)
        page_id = item.get("id")
        version_data = item.get("version")
        version = version_data.get("number") if isinstance(version_data, dict) else None
        if not isinstance(page_id, str) or not isinstance(version, int):
            raise AtlassianApiError("Confluence create response did not contain page id and version")
        return ConfluencePage(id=page_id, title=title, body=body, version=version)

    def update_page(self, page: ConfluencePage, body: str) -> ConfluencePage:
        payload = {
            "type": "page",
            "title": page.title,
            "space": {"key": self.config.confluence_space_key},
            "version": {"number": page.version + 1},
            "body": {"storage": {"value": body, "representation": "storage"}},
        }
        item = self._request(
            "PUT",
            f"/wiki/rest/api/content/{quote(page.id, safe='')}",
            payload,
        )
        page_id = item.get("id")
        version = item.get("version", {}).get("number")
        if not isinstance(page_id, str) or not isinstance(version, int):
            raise AtlassianApiError("Confluence update response did not contain page id and version")
        return ConfluencePage(id=page_id, title=page.title, body=body, version=version)

    def upsert_issue_page(self, issue: JiraIssue) -> ConfluencePage:
        generated_content = render_issue_confluence_storage(issue)
        page = self.find_page_by_issue_key(issue.key)
        if page is None:
            title = f"{issue.key}: {issue_values(issue)['summary']}"
            return self.create_page(title, wrap_managed_section(generated_content))

        try:
            merged_body = merge_managed_section(page.body, generated_content)
        except ManagedSectionError as exc:
            raise ManagedSectionError(
                f"Page {page.id} for {issue.key} is not safely sync-managed; "
                "add the approved DOC-SYNC markers before updating"
            ) from exc
        return self.update_page(page, merged_body)
