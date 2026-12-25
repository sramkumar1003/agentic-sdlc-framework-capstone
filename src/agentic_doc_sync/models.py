from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class JiraIssue:
    key: str
    fields: Mapping[str, object]


@dataclass(frozen=True)
class ConfluencePage:
    id: str
    title: str
    body: str
    version: int
