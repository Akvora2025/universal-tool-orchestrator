"""Unauthenticated HTTPS client for official GitHub Releases API."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

from updater.semver import InvalidVersionError, SemVer, parse_semver

ALLOWED_GITHUB_HOSTS = {
    "api.github.com",
    "github.com",
    "objects.githubusercontent.com",
    "codeload.github.com",
}


class GitHubReleaseError(RuntimeError):
    """Structured error from GitHub Releases API retrieval."""

    def __init__(self, reason: str, message: str) -> None:
        super().__init__(message)
        self.reason = reason


@dataclass(frozen=True)
class ReleaseInfo:
    tag_name: str
    version: str
    name: str
    body: str
    prerelease: bool
    published_at: str
    html_url: str
    zipball_url: str
    assets: tuple[dict[str, Any], ...]


def validate_https_url(url: str, allowed_hosts: set[str] | None = None) -> str:
    """Ensure a remote URL uses HTTPS and optionally matches allowed hosts."""
    parsed = urlparse(url)
    if parsed.scheme.lower() != "https" or not parsed.netloc:
        raise GitHubReleaseError("invalid_url", f"Refusing non-HTTPS or malformed URL: {url!r}")
    host = parsed.hostname or ""
    if allowed_hosts is not None and host.lower() not in allowed_hosts:
        raise GitHubReleaseError("untrusted_host", f"Refusing untrusted download host: {host!r}")
    return url


def _fetch_json(url: str, user_agent: str, timeout: float = 10.0) -> Any:
    validate_https_url(url, {"api.github.com"})
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": user_agent,
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise GitHubReleaseError("not_found", "No published GitHub release found (404).") from exc
        if exc.code in (403, 429):
            reset = exc.headers.get("X-RateLimit-Reset") if exc.headers else None
            suffix = f" (rate limit reset: {reset})" if reset else ""
            raise GitHubReleaseError("rate_limited", f"GitHub API rate limit reached ({exc.code}){suffix}.") from exc
        raise GitHubReleaseError("http_error", f"GitHub API returned HTTP {exc.code}.") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise GitHubReleaseError("network_error", f"Network error contacting GitHub API: {exc}") from exc

    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise GitHubReleaseError("invalid_response", "GitHub API returned invalid JSON.") from exc


def _parse_release_item(item: Any) -> ReleaseInfo:
    if not isinstance(item, dict):
        raise GitHubReleaseError("invalid_response", "Release payload is not a JSON object.")
    if item.get("draft"):
        raise GitHubReleaseError("draft_release", "Release is a draft and not eligible.")

    tag_name = item.get("tag_name")
    if not isinstance(tag_name, str) or not tag_name.strip():
        raise GitHubReleaseError("missing_tag", "Release payload is missing tag_name.")

    try:
        parsed_ver: SemVer = parse_semver(tag_name)
    except InvalidVersionError as exc:
        raise GitHubReleaseError("invalid_tag", f"Release tag {tag_name!r} is not valid SemVer.") from exc

    is_prerelease = bool(item.get("prerelease", False)) or parsed_ver.is_prerelease
    raw_assets = item.get("assets") or []
    assets = tuple(a for a in raw_assets if isinstance(a, dict))

    return ReleaseInfo(
        tag_name=tag_name.strip(),
        version=parsed_ver.normalized,
        name=str(item.get("name") or tag_name).strip(),
        body=str(item.get("body") or "").strip(),
        prerelease=is_prerelease,
        published_at=str(item.get("published_at") or ""),
        html_url=str(item.get("html_url") or ""),
        zipball_url=str(item.get("zipball_url") or ""),
        assets=assets,
    )


def fetch_latest_eligible_release(
    latest_endpoint: str,
    list_endpoint: str,
    channel: str = "stable",
    installed_version: str = "1.0.0",
    fetcher: Any = _fetch_json,
) -> ReleaseInfo:
    """Fetch the latest published release eligible for the selected channel."""
    ua = f"Akvora-Universal-Tool-Orchestrator/{installed_version}"

    if channel == "stable":
        data = fetcher(latest_endpoint, ua)
        release = _parse_release_item(data)
        if release.prerelease:
            raise GitHubReleaseError("prerelease_filtered", "Latest endpoint returned a prerelease on stable channel.")
        return release

    if channel == "prerelease":
        items = fetcher(list_endpoint, ua)
        if not isinstance(items, list):
            raise GitHubReleaseError("invalid_response", "Releases list payload is not a JSON array.")
        eligible: list[tuple[SemVer, ReleaseInfo]] = []
        for item in items:
            if not isinstance(item, dict) or item.get("draft"):
                continue
            try:
                rel = _parse_release_item(item)
                eligible.append((parse_semver(rel.version), rel))
            except GitHubReleaseError:
                continue
        if not eligible:
            raise GitHubReleaseError("not_found", "No eligible published releases found.")
        eligible.sort(key=lambda pair: pair[0], reverse=True)
        return eligible[0][1]

    raise GitHubReleaseError("invalid_channel", f"Unsupported update channel: {channel!r}")


def fetch_release_by_tag(
    list_endpoint: str,
    tag_name: str,
    installed_version: str = "1.0.0",
    fetcher: Any = _fetch_json,
) -> ReleaseInfo:
    """Fetch a specific published GitHub release by tag (e.g. 'v1.0.0')."""
    ua = f"Akvora-Universal-Tool-Orchestrator/{installed_version}"
    clean_tag = tag_name if tag_name.startswith("v") else f"v{tag_name}"
    tag_url = f"{list_endpoint.rstrip('/')}/tags/{clean_tag}"
    data = fetcher(tag_url, ua)
    return _parse_release_item(data)
