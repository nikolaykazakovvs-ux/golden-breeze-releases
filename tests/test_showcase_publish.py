"""Offline unit and loopback integration tests for showcase cloud delivery.

Exercises:
  - `.github/workflows/showcase.yml` static security invariants (SHA-pinned
    actions, triggers, Europe/Kyiv schedule, read-only GITHUB_TOKEN, single-repo
    scoped GitHub App token only on delta, zero payload/event script injection,
    zero artifact execution).
  - Read-only Git Merkle tree computation, Windows CRLF / Linux LF parity,
    allowed showcase path enforcement, secret/leak content guards, and release
    JSON contract validation.
  - Offline GitHub GraphQL/REST + GitHub Pages state machine probes: no-delta
    zero-write guarantee, `createCommitOnBranch` signature/parent/tree checks,
    lost-response recovery without re-signing or duplicate PRs, fork-PR
    isolation, exact-SHA merge without protection bypass, bounded Pages delivery
    verification across RU/UK/EN and affected public pages, and real loopback
    HTTP CLI execution with secret redaction.
"""

from __future__ import annotations

import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from typing import Any
import unittest
import urllib.parse

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "tools"))

import showcase_publish as sp  # noqa: E402
import showcase_input as si  # noqa: E402


def _git(cwd: pathlib.Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    env = sp.sanitized_subprocess_env()
    # Unit tests use disposable fixture repositories and fictional authors.
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env.pop("GIT_CONFIG_COUNT", None)
    env.pop("GIT_CONFIG_PARAMETERS", None)
    env["GIT_AUTHOR_NAME"] = "Test Builder"
    env["GIT_AUTHOR_EMAIL"] = "builder@example.invalid"
    env["GIT_COMMITTER_NAME"] = "Test Builder"
    env["GIT_COMMITTER_EMAIL"] = "builder@example.invalid"
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        check=True,
    )
    return proc.stdout


def _create_isolated_fixture_repo(dest: pathlib.Path) -> tuple[str, str, dict[str, tuple[str, str]], dict[str, bytes]]:
    """Exports real HEAD archive into an isolated temp Git repo without touching REPO_ROOT."""
    dest.mkdir(parents=True, exist_ok=True)
    archive_bytes = _git(REPO_ROOT, "archive", "--format=tar", "HEAD")
    _git(dest, "init", "-q", "-b", "main")
    _git(dest, "config", "core.autocrlf", "false")
    subprocess.run(
        ["tar", "-xf", "-"],
        cwd=str(dest),
        input=archive_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    shutil.copy2(
        REPO_ROOT / "showcase" / "approved.json",
        dest / "showcase" / "approved.json",
    )
    _git(dest, "add", "-A")
    _git(dest, "commit", "-q", "-m", "fixture base")
    return _read_fixture_head(dest)


def _read_fixture_head(dest: pathlib.Path) -> tuple[str, str, dict[str, tuple[str, str]], dict[str, bytes]]:
    base_oid = _git(dest, "rev-parse", "HEAD").decode("ascii").strip()
    tree_oid = _git(dest, "rev-parse", "HEAD^{tree}").decode("ascii").strip()

    raw_ls = _git(dest, "ls-tree", "-r", "-z", "--full-tree", "HEAD")
    entries: dict[str, tuple[str, str]] = {}
    blobs: dict[str, bytes] = {}
    for rec in raw_ls.split(b"\0"):
        if not rec:
            continue
        meta, path_b = rec.split(b"\t", 1)
        mode_b, _typ_b, oid_b = meta.split(b" ")
        rel = path_b.decode("utf-8")
        entries[rel] = (mode_b.decode("ascii"), oid_b.decode("ascii"))
        if rel in sp.ALLOWED_SHOWCASE_SET:
            blobs[rel] = (dest / rel).read_bytes().replace(b"\r\n", b"\n")
    return base_oid, tree_oid, entries, blobs


class FakeGitHubAndPagesState:
    """In-memory simulation of GitHub GraphQL/REST API and GitHub Pages CDN."""

    def __init__(
        self,
        *,
        base_oid: str,
        base_tree_oid: str,
        base_entries: dict[str, tuple[str, str]],
        base_showcase_blobs: dict[str, bytes],
        expected_token: str = "ghs_SimulatedAppInstallationToken1234567890",
    ) -> None:
        self.expected_token = expected_token
        self.checks_token: str | None = None
        self.repo_id = "R_kgDOGoldenBreezeShowcase"
        self.main_oid = base_oid
        self.main_tree_oid = base_tree_oid
        self.tree_entries_by_commit: dict[str, dict[str, tuple[str, str]]] = {
            base_oid: dict(base_entries)
        }
        self.blobs_by_commit: dict[str, dict[str, bytes]] = {
            base_oid: dict(base_showcase_blobs)
        }
        self.commits: dict[str, dict[str, Any]] = {
            base_oid: {
                "oid": base_oid,
                "tree": {"oid": base_tree_oid},
                "parents": {"totalCount": 1, "nodes": [{"oid": "0" * 40}]},
                "signature": {
                    "isValid": True,
                    "wasSignedByGitHub": True,
                    "state": "VALID",
                },
            }
        }
        self.branches: dict[str, str] = {"main": base_oid}
        self.pulls: dict[int, dict[str, Any]] = {}
        self.next_pr_number = 101
        self.commit_counter = 0

        # Configurable fault/behavior hooks
        self.signature_override: dict[str, Any] | None = None
        self.tree_oid_override: str | None = None
        self.parent_nodes_override: list[dict[str, str]] | None = None
        self.check_runs_sequence: list[list[dict[str, Any]]] = []
        self.main_rules = [{"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": True,
            "required_status_checks": [{"context": "Showcase integrity", "integration_id": 15368}],
        }}]
        self.default_check_runs = [{"name": "Showcase integrity", "app": {"id": 15368}, "status": "completed", "conclusion": "success"}]
        self.checks_status = 200
        self.mergeable_sequence: list[tuple[bool | None, str]] = [
            (True, "clean")
        ]
        self.merge_reject_status: int | None = None
        self.drop_response_once: set[str] = set()
        self.simulate_ref_lag = False
        self.hide_post_sign_head = False
        self.delayed_states = set()
        self.pages_lag_polls: int = 0
        self.pages_stale_paths: set[str] = set()
        self.pages_blobs: dict[str, bytes] = dict(base_showcase_blobs)
        self.pending_pages_blobs: dict[str, bytes] | None = None

        # Telemetry counters
        self.calls: list[tuple[str, str]] = []
        self.create_ref_calls = 0
        self.create_commit_calls = 0
        self.create_pr_calls = 0
        self.merge_pr_calls = 0
        self.close_pr_calls: list[int] = []
        self.pr_reads: dict[int, int] = {}
        self.before_pr_read = lambda number, count: None
        self.before_checks_read = lambda: None
        self.pages_get_calls = 0
        self.pages_saw_auth_header = False

    def _next_oid(self, seed: str) -> str:
        self.commit_counter += 1
        import hashlib

        return hashlib.sha1(
            f"{seed}:{self.commit_counter}".encode("utf-8")
        ).hexdigest()

    def handle(
        self,
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
    ) -> sp.HttpResponse:
        parsed = urllib.parse.urlsplit(url)
        path = parsed.path
        norm_headers = {k.lower(): v for k, v in headers.items()}
        self.calls.append((method.upper(), path))

        # Public GitHub Pages routes
        if path.startswith(f"/{sp.CANONICAL_REPO_NAME}") or path.startswith(
            "/pages/"
        ):
            if "authorization" in norm_headers:
                self.pages_saw_auth_header = True
            self.pages_get_calls += 1
            prefix = (
                f"/{sp.CANONICAL_REPO_NAME}"
                if path.startswith(f"/{sp.CANONICAL_REPO_NAME}")
                else "/pages"
            )
            sub = path[len(prefix) :] or "/"
            if (
                sub == "/" and self.pending_pages_blobs is not None
                and self.pages_lag_polls <= 0
            ):
                for rel_p, data in self.pending_pages_blobs.items():
                    if rel_p not in self.pages_stale_paths:
                        self.pages_blobs[rel_p] = data
                self.pending_pages_blobs = None
            elif self.pages_lag_polls > 0 and sub == "/":
                self.pages_lag_polls -= 1

            route_map = {
                "/": "docs/index.html",
                "/uk/": "docs/uk/index.html",
                "/en/": "docs/en/index.html",
            }
            rel_doc = route_map.get(sub)
            if rel_doc is None and sub.startswith("/"):
                rel_doc = f"docs/{sub.lstrip('/')}"
            if rel_doc is None or rel_doc not in self.pages_blobs:
                return sp.HttpResponse(404, {}, b"Not Found")
            return sp.HttpResponse(
                200,
                {"content-type": "text/html; charset=utf-8"},
                self.pages_blobs[rel_doc],
            )

        # Authenticated GitHub API routes
        auth = norm_headers.get("authorization", "")
        expected = self.checks_token if path.endswith("/check-runs") and self.checks_token else self.expected_token
        if auth != f"Bearer {expected}":
            return sp.HttpResponse(
                401,
                {"content-type": "application/json"},
                json.dumps({"message": "Bad credentials"}).encode("utf-8"),
            )

        if method.upper() == "POST" and path.endswith("/graphql"):
            req = json.loads((body or b"{}").decode("utf-8"))
            query = req.get("query", "")
            variables = req.get("variables") or {}
            return self._handle_graphql(query, variables)

        repo_prefix = f"/repos/{sp.CANONICAL_REPO}"
        if not path.startswith(repo_prefix):
            return sp.HttpResponse(
                404,
                {"content-type": "application/json"},
                json.dumps({"message": "Unknown repository"}).encode("utf-8"),
            )
        sub_api = path[len(repo_prefix) :]
        return self._handle_rest(
            method.upper(), sub_api, parsed.query, body
        )

    def _handle_graphql(
        self, query: str, variables: dict[str, Any]
    ) -> sp.HttpResponse:
        if "InspectShowcaseState" in query:
            branch_ref = str(variables.get("branchRef") or "")
            bname = branch_ref.removeprefix("refs/heads/")
            branch_oid = self.branches.get(bname)
            if self.hide_post_sign_head and self.create_commit_calls:
                branch_oid = self.main_oid
            if self.simulate_ref_lag and branch_oid is not None:
                if not self.create_commit_calls and "create" not in self.delayed_states:
                    self.delayed_states.add("create")
                    branch_oid = None
                elif self.create_commit_calls and "sign" not in self.delayed_states:
                    self.delayed_states.add("sign")
                    branch_oid = self.main_oid
            branch_target = (
                self.commits[branch_oid] if branch_oid in self.commits else None
            )
            payload = {
                "data": {
                    "repository": {
                        "id": self.repo_id,
                        "mainRef": {
                            "target": {
                                "oid": self.main_oid,
                                "tree": {"oid": self.main_tree_oid},
                            }
                        },
                        "branchRef": (
                            {"target": branch_target}
                            if branch_target is not None
                            else None
                        ),
                    }
                }
            }
            return sp.HttpResponse(
                200,
                {"content-type": "application/json"},
                json.dumps(payload).encode("utf-8"),
            )

        if "createRef" in query:
            self.create_ref_calls += 1
            inp = variables["input"]
            bname = str(inp["name"]).removeprefix("refs/heads/")
            oid = str(inp["oid"])
            if bname in self.branches:
                return sp.HttpResponse(
                    200,
                    {"content-type": "application/json"},
                    json.dumps(
                        {"errors": [{"message": "Reference already exists"}]}
                    ).encode("utf-8"),
                )
            self.branches[bname] = oid
            if "createRef" in self.drop_response_once:
                self.drop_response_once.remove("createRef")
                raise sp.TransientTransportError("Simulated lost createRef response")
            return sp.HttpResponse(
                200,
                {"content-type": "application/json"},
                json.dumps(
                    {
                        "data": {
                            "createRef": {
                                "ref": {"name": bname, "target": {"oid": oid}}
                            }
                        }
                    }
                ).encode("utf-8"),
            )

        if "createCommitOnBranch" in query:
            self.create_commit_calls += 1
            inp = variables["input"]
            bname = inp["branch"]["branchName"]
            repo_nwo = inp["branch"]["repositoryNameWithOwner"]
            if repo_nwo != sp.CANONICAL_REPO or bname == "main":
                return sp.HttpResponse(
                    200,
                    {"content-type": "application/json"},
                    json.dumps(
                        {"errors": [{"message": "Forbidden branch target"}]}
                    ).encode("utf-8"),
                )
            exp_head = inp["expectedHeadOid"]
            cur_head = self.branches.get(bname)
            if cur_head != exp_head:
                return sp.HttpResponse(
                    200,
                    {"content-type": "application/json"},
                    json.dumps(
                        {
                            "errors": [
                                {
                                    "message": f"Expected branch to point to {exp_head} but got {cur_head}"
                                }
                            ]
                        }
                    ).encode("utf-8"),
                )

            new_entries = dict(self.tree_entries_by_commit[cur_head])
            new_blobs = dict(self.blobs_by_commit[cur_head])
            for addition in inp["fileChanges"].get("additions") or []:
                fpath = addition["path"]
                raw = base64.b64decode(addition["contents"])
                boid = sp.git_blob_oid(raw)
                new_entries[fpath] = ("100644", boid)
                new_blobs[fpath] = raw

            computed_tree = (
                self.tree_oid_override or sp.compute_git_tree_oid(new_entries)
            )
            new_commit_oid = self._next_oid(computed_tree)
            parent_nodes = self.parent_nodes_override or [{"oid": cur_head}]
            sig = self.signature_override or {
                "isValid": True,
                "wasSignedByGitHub": True,
                "state": "VALID",
            }
            commit_obj = {
                "oid": new_commit_oid,
                "url": f"https://github.com/{sp.CANONICAL_REPO}/commit/{new_commit_oid}",
                "tree": {"oid": computed_tree},
                "parents": {
                    "totalCount": len(parent_nodes),
                    "nodes": parent_nodes,
                },
                "signature": sig,
            }
            self.commits[new_commit_oid] = commit_obj
            self.tree_entries_by_commit[new_commit_oid] = new_entries
            self.blobs_by_commit[new_commit_oid] = new_blobs
            self.branches[bname] = new_commit_oid

            if "createCommitOnBranch" in self.drop_response_once:
                self.drop_response_once.remove("createCommitOnBranch")
                raise sp.TransientTransportError(
                    "Simulated lost createCommitOnBranch response"
                )

            return sp.HttpResponse(
                200,
                {"content-type": "application/json"},
                json.dumps(
                    {"data": {"createCommitOnBranch": {"commit": commit_obj}}}
                ).encode("utf-8"),
            )

        raise AssertionError(f"Unexpected GraphQL query: {query}")

    def _handle_rest(
        self,
        method: str,
        sub_api: str,
        query_str: str,
        body: bytes | None,
    ) -> sp.HttpResponse:
        if method == "GET" and sub_api == "/rules/branches/main":
            return sp.HttpResponse(200, {}, json.dumps(self.main_rules).encode())
        if method == "GET" and sub_api == "/pulls":
            open_prs = [
                p for p in self.pulls.values() if p["state"] == "open"
            ]
            return sp.HttpResponse(
                200,
                {"content-type": "application/json"},
                json.dumps(open_prs).encode("utf-8"),
            )

        compare = re.fullmatch(r"/compare/([0-9a-f]{40})\.\.\.([0-9a-f]{40})", sub_api)
        if method == "GET" and compare:
            older, newer = compare.groups()
            parents = self.commits[newer]["parents"]["nodes"]
            response = {"status": "ahead" if {"oid": older} in parents else "diverged",
                        "merge_base_commit": {"sha": older}}
            return sp.HttpResponse(200, {}, json.dumps(response).encode("utf-8"))

        if method == "POST" and sub_api == "/pulls":
            self.create_pr_calls += 1
            req = json.loads((body or b"{}").decode("utf-8"))
            head_branch = req["head"]
            base_branch = req["base"]
            for existing in self.pulls.values():
                if (
                    existing["state"] == "open"
                    and existing["head"]["ref"] == head_branch
                    and existing["head"]["repo"]["full_name"]
                    == sp.CANONICAL_REPO
                ):
                    return sp.HttpResponse(
                        422,
                        {"content-type": "application/json"},
                        json.dumps(
                            {"message": "A pull request already exists"}
                        ).encode("utf-8"),
                    )
            pr_num = self.next_pr_number
            self.next_pr_number += 1
            head_sha = self.branches[head_branch]
            pr_obj = {
                "number": pr_num,
                "state": "open",
                "draft": False,
                "merged": False,
                "title": req["title"],
                "body": req["body"],
                "user": {"id": 368104345, "login": "golden-breeze-showcase-sync[bot]", "type": "Bot"},
                "head": {
                    "ref": head_branch,
                    "sha": head_sha,
                    "repo": {"full_name": sp.CANONICAL_REPO},
                },
                "base": {
                    "ref": base_branch,
                    "sha": self.main_oid,
                    "repo": {"full_name": sp.CANONICAL_REPO},
                },
                "mergeable": True,
                "mergeable_state": "clean",
            }
            self.pulls[pr_num] = pr_obj
            if "create_pr" in self.drop_response_once:
                self.drop_response_once.remove("create_pr")
                raise sp.TransientTransportError("Simulated lost POST /pulls response")
            return sp.HttpResponse(
                201,
                {"content-type": "application/json"},
                json.dumps(pr_obj).encode("utf-8"),
            )

        m_pr = re.fullmatch(r"/pulls/(\d+)", sub_api)
        if method == "PATCH" and m_pr:
            pr_num = int(m_pr.group(1))
            assert json.loads(body or "{}") == {"state": "closed"}
            self.close_pr_calls.append(pr_num)
            self.pulls[pr_num]["state"] = "closed"
            if "close_pr" in self.drop_response_once:
                self.drop_response_once.remove("close_pr")
                raise sp.TransientTransportError("Simulated lost PATCH /pulls response")
            return sp.HttpResponse(200, {}, b"{}")
        if method == "GET" and m_pr:
            pr_num = int(m_pr.group(1))
            self.pr_reads[pr_num] = self.pr_reads.get(pr_num, 0) + 1
            self.before_pr_read(pr_num, self.pr_reads[pr_num])
            pr = dict(self.pulls[pr_num])
            if pr["state"] == "open" and self.mergeable_sequence:
                m_val, m_state = (
                    self.mergeable_sequence.pop(0)
                    if len(self.mergeable_sequence) > 1
                    else self.mergeable_sequence[0]
                )
                pr["mergeable"] = m_val
                pr["mergeable_state"] = m_state
            pr["base"] = dict(pr["base"], sha=self.main_oid)
            head_ref = pr["head"]["ref"]
            if head_ref in self.branches and pr["head"]["repo"]["full_name"] == sp.CANONICAL_REPO:
                pr["head"] = dict(pr["head"], sha=self.branches[head_ref])
            return sp.HttpResponse(
                200,
                {"content-type": "application/json"},
                json.dumps(pr).encode("utf-8"),
            )

        m_files = re.fullmatch(r"/pulls/(\d+)/files", sub_api)
        if method == "GET" and m_files:
            pr_num = int(m_files.group(1))
            pr = self.pulls[pr_num]
            head_sha = pr["head"]["sha"]
            base_sha = pr["base"]["sha"]
            head_entries = self.tree_entries_by_commit[head_sha]
            base_entries = self.tree_entries_by_commit[base_sha]
            diff_files = []
            for path_key in sorted(head_entries):
                if head_entries[path_key] != base_entries.get(path_key):
                    diff_files.append(
                        {
                            "filename": path_key,
                            "status": "modified"
                            if path_key in base_entries
                            else "added",
                            "sha": head_entries[path_key][1],
                        }
                    )
            return sp.HttpResponse(
                200,
                {"content-type": "application/json"},
                json.dumps(diff_files).encode("utf-8"),
            )

        m_checks = re.fullmatch(r"/commits/([0-9a-f]{40})/check-runs", sub_api)
        if method == "GET" and m_checks:
            self.before_checks_read()
            runs = (
                self.check_runs_sequence.pop(0)
                if self.check_runs_sequence
                else self.default_check_runs
            )
            return sp.HttpResponse(
                self.checks_status,
                {"content-type": "application/json"},
                json.dumps({"total_count": len(runs), "check_runs": runs}).encode(
                    "utf-8"
                ),
            )

        m_merge = re.fullmatch(r"/pulls/(\d+)/merge", sub_api)
        if method == "PUT" and m_merge:
            self.merge_pr_calls += 1
            pr_num = int(m_merge.group(1))
            pr = self.pulls[pr_num]
            req = json.loads((body or b"{}").decode("utf-8"))
            if self.merge_reject_status is not None:
                return sp.HttpResponse(
                    self.merge_reject_status,
                    {"content-type": "application/json"},
                    json.dumps(
                        {"message": "Required status check or review missing"}
                    ).encode("utf-8"),
                )
            head_sha = self.branches[pr["head"]["ref"]]
            if req.get("sha") != head_sha:
                return sp.HttpResponse(
                    409,
                    {"content-type": "application/json"},
                    json.dumps(
                        {"message": "Head branch was modified"}
                    ).encode("utf-8"),
                )
            merge_sha = self._next_oid(f"merge:{head_sha}")
            head_tree = self.commits[head_sha]["tree"]["oid"]
            self.commits[merge_sha] = {
                "oid": merge_sha,
                "tree": {"oid": head_tree},
                "parents": {
                    "totalCount": 2,
                    "nodes": [{"oid": self.main_oid}, {"oid": head_sha}],
                },
                "signature": {
                    "isValid": True,
                    "wasSignedByGitHub": True,
                    "state": "VALID",
                },
            }
            self.tree_entries_by_commit[merge_sha] = dict(
                self.tree_entries_by_commit[head_sha]
            )
            self.blobs_by_commit[merge_sha] = dict(
                self.blobs_by_commit[head_sha]
            )
            self.main_oid = merge_sha
            self.main_tree_oid = head_tree
            self.branches["main"] = merge_sha
            pr["state"] = "closed"
            pr["merged"] = True
            self.pending_pages_blobs = dict(self.blobs_by_commit[merge_sha])

            if "merge_pr" in self.drop_response_once:
                self.drop_response_once.remove("merge_pr")
                raise sp.TransientTransportError("Simulated lost merge response")

            return sp.HttpResponse(
                200,
                {"content-type": "application/json"},
                json.dumps(
                    {
                        "sha": merge_sha,
                        "merged": True,
                        "message": "Pull Request successfully merged",
                    }
                ).encode("utf-8"),
            )

        raise AssertionError(f"Unhandled mock REST call: {method} {sub_api}")


class InMemoryTransport:
    def __init__(self, state: FakeGitHubAndPagesState) -> None:
        self.state = state

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: Any = None,
        body: bytes | None = None,
        timeout: float = 30.0,
    ) -> sp.HttpResponse:
        return self.state.handle(method, url, dict(headers or {}), body)


class FakeClock:
    def __init__(self) -> None:
        self.now = 100.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


class TestWorkflowContract(unittest.TestCase):
    """Audits `.github/workflows/showcase.yml` against security & trigger rules."""

    def setUp(self) -> None:
        self.workflow_path = (
            REPO_ROOT / ".github" / "workflows" / "showcase.yml"
        )
        self.text = self.workflow_path.read_text(encoding="utf-8")

    def test_all_actions_pinned_to_full_commit_sha(self) -> None:
        uses_matches = re.findall(r"^\s*-?\s*uses:\s*([^\s#]+)", self.text, re.M)
        self.assertGreaterEqual(len(uses_matches), 7)
        sha_pin_re = re.compile(r"^actions/[a-z0-9-]+@[0-9a-f]{40}$")
        for ref in uses_matches:
            self.assertRegex(
                ref,
                sha_pin_re,
                f"GitHub Action must be pinned to official 40-hex SHA: {ref}",
            )

    def test_required_triggers_and_kyiv_schedule_present(self) -> None:
        for rel_type in (
            "published",
            "edited",
            "deleted",
            "unpublished",
            "released",
            "prereleased",
        ):
            relay = self.workflow_path.with_name("showcase-release.yml").read_text(encoding="utf-8")
            self.assertIn(rel_type, relay)
            self.assertIn("permissions: {}", relay)
            self.assertNotIn("secrets.", relay)
        self.assertIn("repository_dispatch:", self.text)
        self.assertIn("- showcase-approved-v1", self.text)
        self.assertEqual(
            self.text.count("python tools/showcase_input.py --repo-root ."),
            3,
        )
        integrity = self.workflow_path.with_name(
            "showcase-integrity.yml"
        ).read_text(encoding="utf-8")
        self.assertIn(
            "python tools/showcase_input.py --repo-root . --verify-candidate ../candidate/showcase/approved.json",
            integrity,
        )
        self.assertIn(
            "git add --update -- README*.md CHANGELOG.md docs/ showcase/approved.json",
            integrity,
        )
        self.assertIn("workflow_dispatch:", self.text)
        self.assertIn("cron: '0 10 * * *'", self.text)
        self.assertIn("timezone: 'Europe/Kyiv'", self.text)
        self.assertIn("'showcase/**'", self.text)

        # Fork/untrusted triggers must not be registered under `on:`
        on_section = self.text.split("\npermissions:", 1)[0]
        self.assertNotIn("pull_request:", on_section)
        self.assertNotIn("pull_request_target:", on_section)
        self.assertIn("workflow_run:", on_section)
        self.assertIn("github.event.workflow_run.head_repository.full_name == github.repository", self.text)
        self.assertIn("github.ref == 'refs/heads/main'", self.text)
        self.assertIn("environment: showcase-publish", self.text)
        self.assertIn("checks: read", self.text)
        self.assertIn("SHOWCASE_CHECKS_TOKEN: ${{ github.token }}", self.text)

    def test_least_privilege_tokens_and_zero_injection_or_artifact_exec(self) -> None:
        self.assertIn("app-id: ${{ vars.SHOWCASE_APP_ID }}", self.text)
        self.assertIn(
            "private-key: ${{ secrets.SHOWCASE_APP_PRIVATE_KEY }}", self.text
        )
        self.assertIn("owner: nikolaykazakovvs-ux", self.text)
        self.assertIn("repositories: golden-breeze-releases", self.text)
        self.assertIn("permission-contents: write", self.text)
        self.assertIn("permission-pull-requests: write", self.text)
        self.assertEqual(
            self.text.count("actions/create-github-app-token@"),
            1,
            "App token must be minted only once in publish stage",
        )
        # No additional permission-* inputs granted to App token
        perm_inputs = re.findall(r"permission-[a-z-]+:\s*\S+", self.text)
        self.assertEqual(
            sorted(perm_inputs),
            ["permission-contents: write", "permission-pull-requests: write"],
        )

        # No client_payload or untrusted github.event interpolation
        self.assertNotIn("client_payload", self.text)
        self.assertNotIn("upload-artifact", self.text)
        self.assertNotIn("download-artifact", self.text)
        self.assertNotIn("PAT", self.text)

        # Every checkout targets trusted main of golden-breeze-releases with persist-credentials: false
        checkout_count = self.text.count("actions/checkout@")
        self.assertEqual(checkout_count, 3)
        self.assertEqual(
            self.text.count(
                "repository: nikolaykazakovvs-ux/golden-breeze-releases"
            ),
            3,
        )
        self.assertEqual(self.text.count("ref: refs/heads/main"), 3)
        self.assertEqual(self.text.count("persist-credentials: false"), 3)


class TestWorkspaceVerification(unittest.TestCase):
    """Tests read-only Git tree hashing, path allowlists, and content guards."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp_ctx = tempfile.TemporaryDirectory(prefix="showcase-test-fixture-")
        cls.fixture_dir = pathlib.Path(cls._tmp_ctx.name) / "repo"
        (
            cls.base_oid,
            cls.base_tree_oid,
            cls.base_entries,
            cls.base_blobs,
        ) = _create_isolated_fixture_repo(cls.fixture_dir)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp_ctx.cleanup()

    def _clone_working_copy(self, parent: pathlib.Path) -> pathlib.Path:
        wc = parent / "wc"
        _git(parent, "clone", "-q", str(self.fixture_dir), str(wc))
        _git(wc, "config", "core.autocrlf", "false")
        return wc

    def test_pure_python_tree_hash_matches_real_repo_head_and_sort_edge_cases(self) -> None:
        actual_head_tree = (
            _git(REPO_ROOT, "rev-parse", "HEAD^{tree}").decode("ascii").strip()
        )
        entries = sp._read_head_tree_entries(REPO_ROOT)
        self.assertEqual(sp.compute_git_tree_oid(entries), actual_head_tree)

        # Verify Git directory vs file sorting edge case (`foo` dir vs `foo-bar`, `foo.txt`, `foo0`)
        with tempfile.TemporaryDirectory(prefix="tree-sort-") as td:
            tpath = pathlib.Path(td)
            _git(tpath, "init", "-q", "-b", "main")
            (tpath / "foo").mkdir()
            (tpath / "foo" / "inside.txt").write_bytes(b"in\n")
            (tpath / "foo-bar").write_bytes(b"dash\n")
            (tpath / "foo.txt").write_bytes(b"dot\n")
            (tpath / "foo0").write_bytes(b"zero\n")
            _git(tpath, "add", "-A")
            _git(tpath, "commit", "-q", "-m", "sort edge")
            git_tree = (
                _git(tpath, "rev-parse", "HEAD^{tree}").decode("ascii").strip()
            )
            py_tree = sp.compute_git_tree_oid(sp._read_head_tree_entries(tpath))
            self.assertEqual(py_tree, git_tree)

    def test_verify_clean_and_delta_matches_native_git_tree_without_touching_index(self) -> None:
        with tempfile.TemporaryDirectory(prefix="verify-delta-") as td:
            wc = self._clone_working_copy(pathlib.Path(td))
            clean_res = sp.verify_workspace(
                wc, env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO}
            )
            self.assertFalse(clean_res.has_delta)
            self.assertEqual(clean_res.expected_tree_oid, self.base_tree_oid)
            self.assertEqual(clean_res.changed_paths, ())

            # Introduce a valid public text edit in CHANGELOG.md (even with CRLF bytes on disk!)
            orig_changelog = (wc / "CHANGELOG.md").read_bytes()
            updated_lf = orig_changelog.replace(b"\r\n", b"\n") + b"\n<!-- verified-sync -->\n"
            (wc / "CHANGELOG.md").write_bytes(updated_lf.replace(b"\n", b"\r\n"))

            # Force Git to recheck clean tracked content instead of trusting cached file metadata.
            # Plain 'git status' may otherwise appear read-only depending on checkout timing.
            readme = wc / "README.md"
            stamp = readme.stat().st_mtime_ns - 10_000_000_000
            os.utime(readme, ns=(stamp, stamp))
            index_before = (wc / ".git" / "index").read_bytes()
            index_mtime_before = (wc / ".git" / "index").stat().st_mtime_ns
            delta_res = sp.verify_workspace(
                wc, env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO}
            )
            index_mtime_after = (wc / ".git" / "index").stat().st_mtime_ns

            self.assertEqual(index_mtime_before, index_mtime_after)
            self.assertEqual(index_before, (wc / ".git" / "index").read_bytes())
            self.assertTrue(delta_res.has_delta)
            self.assertEqual(delta_res.changed_paths, ("CHANGELOG.md",))
            self.assertNotIn(b"\r\n", delta_res.changed_contents["CHANGELOG.md"])

            # Verify computed expected_tree_oid equals native Git commit tree OID in a separate clone
            verify_clone = pathlib.Path(td) / "native-check"
            _git(pathlib.Path(td), "clone", "-q", str(self.fixture_dir), str(verify_clone))
            _git(verify_clone, "config", "core.autocrlf", "false")
            (verify_clone / "CHANGELOG.md").write_bytes(updated_lf)
            _git(verify_clone, "add", "CHANGELOG.md")
            _git(verify_clone, "commit", "-q", "-m", "check tree")
            native_tree = (
                _git(verify_clone, "rev-parse", "HEAD^{tree}")
                .decode("ascii")
                .strip()
            )
            self.assertEqual(delta_res.expected_tree_oid, native_tree)

    def test_rejects_foreign_files_forbidden_paths_staged_changes_and_leaks(self) -> None:
        with tempfile.TemporaryDirectory(prefix="verify-guards-") as td:
            tdir = pathlib.Path(td)
            wc = self._clone_working_copy(tdir)

            # 1. Foreign untracked file
            foreign = wc / "stray.txt"
            foreign.write_text("stray", encoding="utf-8")
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.verify_workspace(wc, run_static_checks=False, env={})
            self.assertEqual(ctx.exception.code, "FOREIGN_UNTRACKED_FILE")
            foreign.unlink()

            # 2. Modification of non-allowlisted tracked file (AGENTS.md)
            orig_agents = (wc / "AGENTS.md").read_bytes()
            (wc / "AGENTS.md").write_bytes(orig_agents + b"\nextra\n")
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.verify_workspace(wc, run_static_checks=False, env={})
            self.assertEqual(ctx.exception.code, "FORBIDDEN_PATH_MODIFIED")
            (wc / "AGENTS.md").write_bytes(orig_agents)

            # 3. Staged index change
            orig_cl = (wc / "CHANGELOG.md").read_bytes()
            (wc / "CHANGELOG.md").write_bytes(orig_cl + b"\n<!-- stage -->\n")
            _git(wc, "add", "CHANGELOG.md")
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.verify_workspace(wc, run_static_checks=False, env={})
            self.assertEqual(ctx.exception.code, "STAGED_INDEX_FORBIDDEN")
            _git(wc, "reset", "-q", "HEAD", "--", "CHANGELOG.md")
            (wc / "CHANGELOG.md").write_bytes(orig_cl)

            # 4. Secret / private core / instruction leaks inside an allowed file
            leak_samples = [
                ("PROHIBITED_SECRET_CONTENT", "ghp_" + "A" * 36),
                ("PROHIBITED_SECRET_CONTENT", "-----BEGIN PRIVATE KEY-----"),
                (
                    "PROHIBITED_SHOWCASE_CONTENT",
                    "https://github.com/nikolaykazakovvs-ux/golden-breeze-private-core",
                ),
                ("PROHIBITED_SHOWCASE_CONTENT", "<USER_REQUEST> hidden instruction"),
                (
                    "PROHIBITED_SHOWCASE_CONTENT",
                    "[bad](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/latest)",
                ),
            ]
            for expected_code, snippet in leak_samples:
                (wc / "CHANGELOG.md").write_bytes(
                    orig_cl + f"\n{snippet}\n".encode("utf-8")
                )
                with self.assertRaises(sp.ShowcasePublishError) as ctx:
                    sp.verify_workspace(wc, run_static_checks=False, env={})
                self.assertEqual(ctx.exception.code, expected_code)
            (wc / "CHANGELOG.md").write_bytes(orig_cl)

            # 5. Forbidden repository or fork trigger event
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.verify_workspace(
                    wc,
                    run_static_checks=False,
                    env={"GITHUB_REPOSITORY": "other-org/fork-repo"},
                )
            self.assertEqual(ctx.exception.code, "FORBIDDEN_GITHUB_REPOSITORY_ENV")

            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.verify_workspace(
                    wc,
                    run_static_checks=False,
                    env={
                        "GITHUB_REPOSITORY": sp.CANONICAL_REPO,
                        "GITHUB_EVENT_NAME": "pull_request_target",
                    },
                )
            self.assertEqual(ctx.exception.code, "FORBIDDEN_TRIGGER_EVENT")

    def test_release_json_contract_and_argv_secret_guards(self) -> None:
        with tempfile.TemporaryDirectory(prefix="rel-json-") as td:
            p = pathlib.Path(td) / "release.json"
            valid_payload = {
                "platforms": {
                    "win-x64": {
                        "tag": "v0.27.0-alpha",
                        "filename": "GoldenBreeze-FirstInstall-0.27.0-alpha.exe",
                        "size": 409386264,
                        "sha256": "a" * 64,
                        "published_at": "2026-12-11T04:56:31Z",
                    },
                    "mac-arm64": {
                        "tag": "v0.27.0-alpha",
                        "filename": "GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg",
                        "size": 210000111,
                        "sha256": "b" * 64,
                        "published_at": "2026-12-11T04:56:31Z",
                    },
                    "mac-x64": {
                        "tag": "v0.27.0-alpha",
                        "filename": "GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg",
                        "size": 220000222,
                        "sha256": "c" * 64,
                        "published_at": "2026-12-11T04:56:31Z",
                    },
                }
            }
            p.write_text(json.dumps(valid_payload), encoding="utf-8")
            parsed = sp.validate_release_metadata_file(p)
            self.assertEqual(len(parsed["platforms"]), 3)

            bad_payload = json.loads(json.dumps(valid_payload))
            bad_payload["platforms"]["win-x64"]["filename"] = "wrong.exe"
            p.write_text(json.dumps(bad_payload), encoding="utf-8")
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.validate_release_metadata_file(p)
            self.assertEqual(ctx.exception.code, "RELEASE_JSON_FILENAME_MISMATCH")

        with self.assertRaises(sp.ShowcasePublishError) as ctx:
            sp.assert_argv_free_of_secrets(["publish", "--token", "secret"])
        self.assertEqual(ctx.exception.code, "SECRET_IN_ARGV_FORBIDDEN")

        with self.assertRaises(sp.ShowcasePublishError) as ctx:
            sp.assert_argv_free_of_secrets(
                ["publish", "--api-url", "https://user:pass@api.github.com"]
            )
        self.assertEqual(ctx.exception.code, "CREDENTIALS_IN_URL_FORBIDDEN")


class TestPublishStateMachine(unittest.TestCase):
    """Offline tests for GraphQL commit signing, PR merge, retries, and Pages checks."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp_ctx = tempfile.TemporaryDirectory(prefix="showcase-pub-fixture-")
        cls.fixture_dir = pathlib.Path(cls._tmp_ctx.name) / "repo"
        (
            cls.base_oid,
            cls.base_tree_oid,
            cls.base_entries,
            cls.base_blobs,
        ) = _create_isolated_fixture_repo(cls.fixture_dir)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp_ctx.cleanup()

    def _make_delta_worktree(self, parent: pathlib.Path) -> pathlib.Path:
        wc = parent / "wc"
        _git(parent, "clone", "-q", str(self.fixture_dir), str(wc))
        _git(wc, "config", "core.autocrlf", "false")
        # Update CHANGELOG.md and docs/first-start.md (triggers affected docs page check too!)
        (wc / "CHANGELOG.md").write_bytes(
            self.base_blobs["CHANGELOG.md"] + b"\n<!-- changelog-sync -->\n"
        )
        (wc / "docs" / "first-start.md").write_bytes(
            self.base_blobs["docs/first-start.md"] + b"\n<!-- first-start-sync -->\n"
        )
        return wc

    def _new_mock_state(self) -> FakeGitHubAndPagesState:
        return FakeGitHubAndPagesState(
            base_oid=self.base_oid,
            base_tree_oid=self.base_tree_oid,
            base_entries=self.base_entries,
            base_showcase_blobs=self.base_blobs,
        )

    def _publish(self, wc: pathlib.Path, state: FakeGitHubAndPagesState, **kwargs):
        clock = FakeClock()
        return sp.publish_showcase(
            wc, token=state.expected_token, run_static_checks=False,
            transport=InMemoryTransport(state), clock=clock, sleeper=clock.sleep,
            env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO, **kwargs.pop("env", {})}, **kwargs,
        )

    def _leave_open_pr(self, wc: pathlib.Path, state: FakeGitHubAndPagesState) -> dict[str, Any]:
        state.merge_reject_status = 405
        with self.assertRaises(sp.ShowcasePublishError) as rejected:
            self._publish(wc, state)
        self.assertEqual(rejected.exception.code, "MERGE_REJECTED_BY_PROTECTION_OR_SHA")
        state.merge_reject_status = None
        return state.pulls[101]

    def _advance_main(self, wc: pathlib.Path, state: FakeGitHubAndPagesState, *, same_tree: bool) -> None:
        if not same_tree:
            (wc / "unrelated.txt").write_text("concurrent main change", encoding="utf-8")
            _git(wc, "add", "unrelated.txt")
        _git(wc, "commit", "-qm", "Advance main", "--allow-empty")
        base, tree = _git(wc, "rev-parse", "HEAD", "HEAD^{tree}").decode().splitlines()
        entries = dict(state.tree_entries_by_commit[self.base_oid])
        if not same_tree:
            entries["unrelated.txt"] = ("100644", sp.git_blob_oid((wc / "unrelated.txt").read_bytes()))
        state.tree_entries_by_commit[base] = entries
        state.blobs_by_commit[base] = dict(self.base_blobs)
        state.commits[base] = {"oid": base, "tree": {"oid": tree},
                               "parents": {"totalCount": 1, "nodes": [{"oid": self.base_oid}]}}
        state.main_oid = state.branches["main"] = base
        state.main_tree_oid = tree

    def test_requires_strict_server_check_before_merge_and_resumes_one_pr(self):
        with tempfile.TemporaryDirectory(prefix="pub-bootstrap-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            good = state.main_rules
            state.main_rules = []
            first = self._publish(wc, state)
            self.assertEqual(first.status, "awaiting_strict_showcase_rule")
            self.assertEqual((state.create_pr_calls, state.merge_pr_calls), (1, 0))
            state.main_rules = good
            second = self._publish(wc, state)
            self.assertEqual(first.pr_number, second.pr_number)
            self.assertEqual((state.create_pr_calls, state.merge_pr_calls), (1, 1))

    def test_recovers_same_signed_pr_only_for_numeric_bot_author(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-author-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            pr = self._leave_open_pr(wc, state)
            bot = pr["user"]
            for author in ({**bot, "id": 42}, {**bot, "id": str(bot["id"])},
                           {**bot, "type": "User"}, {**bot, "login": "other[bot]"}, None):
                with self.subTest(author=author), self.assertRaises(sp.ShowcasePublishError) as refusal:
                    pr["user"] = author
                    self._publish(wc, state)
                self.assertEqual(refusal.exception.code, "PR_AUTHOR_INVALID")
            self.assertEqual((state.close_pr_calls, state.create_pr_calls, state.merge_pr_calls), ([], 1, 1))
            pr["user"] = bot
            self.assertEqual(self._publish(wc, state).pr_number, 101)
            self.assertEqual((state.create_ref_calls, state.create_commit_calls, state.create_pr_calls), (1, 1, 1))

    def test_new_release_replaces_an_older_bot_tree_on_the_same_base(self):
        with tempfile.TemporaryDirectory(prefix="pub-next-release-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            old = self._leave_open_pr(wc, state)
            with (wc / "CHANGELOG.md").open("ab") as output:
                output.write(b"New release note.\n")
            result = self._publish(wc, state)
            self.assertEqual((old["state"], result.pr_number), ("closed", 102))

    def test_editorial_pr_requires_a_verified_approved_snapshot(self):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        key = Ed25519PrivateKey.generate()
        snapshot, _, _, payload = si.validate_snapshot_obj({
            "schema": 1,
            "revision": 1,
            "items": [{
                "id": "released-feature",
                "status": "released",
                "tag": "v0.29.0-alpha",
                "text": {locale: ["Released feature", "Available on all platforms."]
                         for locale in ("en", "uk", "ru", "es", "pt-BR", "zh-CN")},
            }],
        })
        signature = base64.b64encode(key.sign(si.build_signed_message(payload))).decode("ascii")
        signed = si.format_approved_envelope_bytes(snapshot, signature)
        cases = (
            ("empty snapshot", b"{}\n", (), "EXISTING_SHOWCASE_PR_OPEN"),
            ("signed snapshot", signed, (), None),
            ("signed snapshot, unsafe PR", signed, (si.APPROVED_REL_PATH,), "EXISTING_SHOWCASE_PR_OPEN"),
        )
        for name, approved, extra_paths, error in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory(prefix="pub-editorial-") as td:
                wc = pathlib.Path(td) / "wc"
                _git(wc.parent, "clone", "-q", str(self.fixture_dir), str(wc))
                (wc / si.EXPORT_KEY_REL_PATH).write_bytes(base64.b64encode(key.public_key().public_bytes_raw()) + b"\n")
                (wc / si.APPROVED_REL_PATH).write_bytes(approved)
                _git(wc, "add", si.EXPORT_KEY_REL_PATH, si.APPROVED_REL_PATH)
                _git(wc, "commit", "-qm", "Persist approved snapshot", "--allow-empty")
                base, tree, entries, blobs = _read_fixture_head(wc)
                state = FakeGitHubAndPagesState(base_oid=base, base_tree_oid=tree, base_entries=entries,
                                               base_showcase_blobs=blobs)
                editorial_head = "1" * 40
                state.tree_entries_by_commit[editorial_head] = dict(entries)
                for path in ("showcase/releases.json", *extra_paths):
                    state.tree_entries_by_commit[editorial_head][path] = ("100644", "2" * 40)
                repo = {"full_name": sp.CANONICAL_REPO}
                state.pulls[50] = {
                    "number": 50, "state": "open", "merged": False, "user": {"type": "User"},
                    "head": {"ref": "docs/showcase-notes-v029", "sha": editorial_head, "repo": repo},
                    "base": {"ref": "main", "sha": base, "repo": repo},
                }

                # Only the rendered output changes when the final platform ships.
                (wc / "README.md").write_bytes(blobs["README.md"] + b"\nReleased feature\n")
                if error:
                    with self.assertRaises(sp.ShowcasePublishError) as blocked:
                        self._publish(wc, state)
                    self.assertEqual(blocked.exception.code, error)
                    self.assertEqual((state.create_pr_calls, state.merge_pr_calls), (0, 0))
                else:
                    result = self._publish(wc, state)
                    self.assertEqual(result.status, "published_and_verified")
                    self.assertEqual(result.changed_paths, ("README.md",))
                    self.assertNotEqual(result.pr_number, 50)
                self.assertEqual((state.pulls[50]["state"], state.close_pr_calls), ("open", []))

    def test_distinct_trees_sharing_prefix_never_compete_for_a_ref(self):
        prefix = "a" * 12
        base = "b" * 40
        first = sp._branch_options(prefix + "c" * 28, base)
        second = sp._branch_options(prefix + "d" * 28, base)
        self.assertTrue(set(first).isdisjoint(second))

    def test_lost_commit_response_and_stale_reads_do_not_repeat_the_mutation(self):
        with tempfile.TemporaryDirectory(prefix="pub-stale-head-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            state.hide_post_sign_head = True
            state.drop_response_once.add("createCommitOnBranch")
            with self.assertRaises(sp.TransientTransportError):
                self._publish(wc, state)
            self.assertEqual((state.create_commit_calls, state.create_pr_calls), (1, 0))
            state.hide_post_sign_head = False
            self.assertEqual(self._publish(wc, state).status, "published_and_verified")
            self.assertEqual((state.create_commit_calls, state.create_pr_calls), (1, 1))

    def test_replicas_lag_after_branch_creation_and_commit(self):
        with tempfile.TemporaryDirectory(prefix="pub-replica-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            state.simulate_ref_lag = True
            result = self._publish(wc, state)
            self.assertEqual(result.status, "published_and_verified")
            self.assertEqual(state.delayed_states, {"create", "sign"})
            self.assertEqual((state.create_ref_calls, state.create_commit_calls, state.create_pr_calls), (1, 1, 1))

    def test_creation_interrupted_with_two_reserved_names(self):
        with tempfile.TemporaryDirectory(prefix="pub-empty-refs-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            first = self._leave_open_pr(wc, state)
            self._advance_main(wc, state, same_tree=True)
            options = sp._branch_options(state.commits[first["head"]["sha"]]["tree"]["oid"], state.main_oid)
            state.branches[options[1]] = state.main_oid
            reserved = state.main_oid
            rules = state.main_rules
            state.main_rules = []
            first_try = self._publish(wc, state)
            self.assertEqual(state.branches[options[1]], reserved)
            self.assertEqual(first_try.branch_name, options[2])
            del state.branches[options[1]]
            state.main_rules = rules
            resumed = self._publish(wc, state)
            self.assertEqual(resumed.status, "published_and_verified")
            self.assertEqual((resumed.pr_number, resumed.branch_name), (first_try.pr_number, options[2]))
            self.assertEqual(state.create_pr_calls, 2)

    def test_replaces_stale_pr_without_rewriting_old_ref(self) -> None:
        for same_tree in (False, True):
            with self.subTest(same_tree=same_tree), tempfile.TemporaryDirectory(prefix="pub-stale-") as td:
                wc = self._make_delta_worktree(pathlib.Path(td))
                state = self._new_mock_state()
                old = self._leave_open_pr(wc, state)
                old_ref, old_head = old["head"]["ref"], old["head"]["sha"]
                self._advance_main(wc, state, same_tree=same_tree)
                state.drop_response_once.add("close_pr")
                result = self._publish(wc, state)
                self.assertEqual(result.status, "published_and_verified")
                self.assertEqual((old["state"], old["merged"], state.close_pr_calls), ("closed", False, [101]))
                self.assertEqual((result.pr_number, state.branches[old_ref]), (102, old_head))
                self.assertNotEqual(result.branch_name, old_ref)

    def test_rejects_stale_pr_with_bad_provenance_or_racing_head_before_write(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-stale-race-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            old = self._leave_open_pr(wc, state)
            self._advance_main(wc, state, same_tree=False)
            body = old["body"]
            old["body"] = body + "\nchanged"
            with self.assertRaises(sp.ShowcasePublishError) as refusal:
                self._publish(wc, state)
            self.assertEqual(refusal.exception.code, "STALE_PR_PROVENANCE_INVALID")
            old["body"] = body
            race_at = state.pr_reads[101] + 2

            def change_head(number: int, count: int) -> None:
                if number == 101 and count == race_at:
                    state.branches[old["head"]["ref"]] = "c" * 40

            state.before_pr_read = change_head
            with self.assertRaises(sp.ShowcasePublishError) as refusal:
                self._publish(wc, state)
            self.assertEqual(refusal.exception.code, "PR_HEAD_SHA_MISMATCH")
            self.assertEqual((old["state"], state.close_pr_calls, state.create_pr_calls), ("open", [], 1))
            self.assertEqual((state.create_ref_calls, state.create_commit_calls), (1, 1))

    def test_checks_timeout_permission_error_and_main_moved_at_readiness(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-checks-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            state.checks_token = "separate-checks-token"
            checks_env = {"SHOWCASE_CHECKS_TOKEN": state.checks_token}
            state.default_check_runs = []
            with self.assertRaises(sp.ShowcasePublishError) as timeout:
                self._publish(wc, state, env=checks_env, pr_check_max_attempts=2)
            self.assertEqual(timeout.exception.code, "PR_READINESS_TIMEOUT")
            state.checks_status = 403
            with self.assertRaises(sp.ApiStatusError) as refusal:
                self._publish(wc, state, env=checks_env)
            self.assertEqual(refusal.exception.status_code, 403)
            state.checks_status = 200
            state.default_check_runs = [{"name": "Showcase integrity", "app": {"id": 15368}, "status": "completed", "conclusion": "success"}]
            state.before_checks_read = lambda: setattr(state, "main_oid", "e" * 40)
            with self.assertRaises(sp.ShowcasePublishError) as moved:
                self._publish(wc, state, env=checks_env)
            self.assertEqual(moved.exception.code, "REMOTE_MAIN_MOVED_PRE_MERGE")
            self.assertEqual((state.merge_pr_calls, state.close_pr_calls, state.create_pr_calls), (0, [], 1))

    def test_no_delta_performs_zero_network_calls(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-nodelta-") as td:
            wc = pathlib.Path(td) / "wc"
            _git(pathlib.Path(td), "clone", "-q", str(self.fixture_dir), str(wc))
            state = self._new_mock_state()
            receipt = sp.publish_showcase(
                wc,
                run_static_checks=False,
                transport=InMemoryTransport(state),
                env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
            )
            self.assertEqual(receipt.status, "no_delta")
            self.assertFalse(receipt.has_delta)
            self.assertEqual(state.calls, [])

    def test_happy_path_publish_merges_exact_sha_and_verifies_3_locales_plus_affected_docs(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-happy-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            ver = sp.verify_workspace(
                wc,
                run_static_checks=False,
                env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
            )
            state = self._new_mock_state()
            state.mergeable_sequence = [(None, "unknown"), (True, "clean")]
            state.check_runs_sequence = [
                [],
                [{"name": "Showcase integrity", "app": {"id": 15368}, "status": "in_progress", "conclusion": None}],
                state.default_check_runs,
            ]
            state.pages_lag_polls = 2
            clock = FakeClock()

            receipt = sp.publish_showcase(
                wc,
                expect_base_oid=ver.base_oid,
                expect_tree_oid=ver.expected_tree_oid,
                expect_delta_digest=ver.delta_digest,
                token=state.expected_token,
                run_static_checks=False,
                transport=InMemoryTransport(state),
                env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                clock=clock,
                sleeper=clock.sleep,
            )

            self.assertEqual(receipt.status, "published_and_verified")
            self.assertEqual(
                receipt.branch_name,
                f"docs/showcase-{ver.expected_tree_oid}",
            )
            self.assertEqual(state.create_ref_calls, 1)
            self.assertEqual(state.create_commit_calls, 1)
            self.assertEqual(state.create_pr_calls, 1)
            self.assertEqual(state.merge_pr_calls, 1)
            self.assertFalse(state.pages_saw_auth_header)
            assert receipt.pages_verification is not None
            self.assertEqual(receipt.pages_verification["attempts"], 3)
            self.assertEqual(
                receipt.pages_verification["verified_paths"],
                [
                    "docs/index.html",
                    "docs/uk/index.html",
                    "docs/en/index.html",
                    "docs/first-start.md",
                ],
            )

    def test_lost_responses_recover_without_resigning_or_duplicate_prs(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-recovery-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            state = self._new_mock_state()
            state.drop_response_once = {
                "createRef",
                "createCommitOnBranch",
                "create_pr",
                "merge_pr",
            }
            clock = FakeClock()

            receipt = sp.publish_showcase(
                wc,
                token=state.expected_token,
                run_static_checks=False,
                transport=InMemoryTransport(state),
                env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                clock=clock,
                sleeper=clock.sleep,
            )
            self.assertEqual(receipt.status, "published_and_verified")
            # Crucial invariant: createCommitOnBranch was called ONCE (never re-signed!)
            self.assertEqual(state.create_commit_calls, 1)
            self.assertEqual(state.create_pr_calls, 1)
            self.assertEqual(len(state.pulls), 1)

            # Second retry after merge already landed on remote main -> zero new writes!
            second = sp.publish_showcase(
                wc,
                token=state.expected_token,
                run_static_checks=False,
                transport=InMemoryTransport(state),
                env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                clock=clock,
                sleeper=clock.sleep,
            )
            self.assertEqual(second.status, "already_merged_pages_verified")
            self.assertEqual(state.create_commit_calls, 1)
            self.assertEqual(state.create_pr_calls, 1)
            self.assertEqual(state.merge_pr_calls, 1)

    def test_fails_closed_on_invalid_signature_bad_tree_moved_main_competing_pr_and_blocked_merge(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-neg-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            clock = FakeClock()

            # 1. Invalid GitHub signature (`wasSignedByGitHub: False`)
            s_sig = self._new_mock_state()
            s_sig.signature_override = {
                "isValid": True,
                "wasSignedByGitHub": False,
                "state": "VALID",
            }
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.publish_showcase(
                    wc,
                    token=s_sig.expected_token,
                    run_static_checks=False,
                    transport=InMemoryTransport(s_sig),
                    env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                    clock=clock,
                    sleeper=clock.sleep,
                )
            self.assertEqual(ctx.exception.code, "COMMIT_SIGNATURE_INVALID")
            self.assertEqual(s_sig.create_pr_calls, 0)

            # 2. Server tree OID mismatch
            s_tree = self._new_mock_state()
            s_tree.tree_oid_override = "f" * 40
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.publish_showcase(
                    wc,
                    token=s_tree.expected_token,
                    run_static_checks=False,
                    transport=InMemoryTransport(s_tree),
                    env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                    clock=clock,
                    sleeper=clock.sleep,
                )
            self.assertEqual(ctx.exception.code, "COMMIT_TREE_MISMATCH")

            # 3. Remote main moved
            s_moved = self._new_mock_state()
            s_moved.main_oid = "e" * 40
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.publish_showcase(
                    wc,
                    token=s_moved.expected_token,
                    run_static_checks=False,
                    transport=InMemoryTransport(s_moved),
                    env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                    clock=clock,
                    sleeper=clock.sleep,
                )
            self.assertEqual(ctx.exception.code, "REMOTE_MAIN_MOVED")

            # 4. Fork PR with `docs/showcase-*` name is ignored (never adopted!), while same-repo competing PR blocks duplicates
            s_fork = self._new_mock_state()
            s_fork.pulls[50] = {
                "number": 50,
                "state": "open",
                "draft": False,
                "merged": False,
                "title": "fork attempt",
                "head": {
                    "ref": "docs/showcase-forkattack",
                    "sha": "1" * 40,
                    "repo": {"full_name": "attacker/golden-breeze-releases"},
                },
                "base": {
                    "ref": "main",
                    "sha": self.base_oid,
                    "repo": {"full_name": sp.CANONICAL_REPO},
                },
            }
            res_fork = sp.publish_showcase(
                wc,
                token=s_fork.expected_token,
                run_static_checks=False,
                transport=InMemoryTransport(s_fork),
                env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                clock=clock,
                sleeper=clock.sleep,
            )
            self.assertEqual(res_fork.status, "published_and_verified")
            self.assertNotEqual(res_fork.pr_number, 50)
            self.assertFalse(s_fork.pulls[50]["merged"])

            s_comp = self._new_mock_state()
            s_comp.pulls[60] = {
                "number": 60,
                "state": "open",
                "draft": False,
                "merged": False,
                "title": "existing pending showcase PR",
                "head": {
                    "ref": "docs/showcase-olderdelta00",
                    "sha": "2" * 40,
                    "repo": {"full_name": sp.CANONICAL_REPO},
                },
                "base": {
                    "ref": "main",
                    "sha": self.base_oid,
                    "repo": {"full_name": sp.CANONICAL_REPO},
                },
            }
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.publish_showcase(
                    wc,
                    token=s_comp.expected_token,
                    run_static_checks=False,
                    transport=InMemoryTransport(s_comp),
                    env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                    clock=clock,
                    sleeper=clock.sleep,
                )
            self.assertEqual(ctx.exception.code, "EXISTING_SHOWCASE_PR_OPEN")

            # 5. Branch protection blocks merge (405 / blocked state) -> no bypass
            s_prot = self._new_mock_state()
            s_prot.merge_reject_status = 405
            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.publish_showcase(
                    wc,
                    token=s_prot.expected_token,
                    run_static_checks=False,
                    transport=InMemoryTransport(s_prot),
                    env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                    clock=clock,
                    sleeper=clock.sleep,
                )
            self.assertEqual(
                ctx.exception.code, "MERGE_REJECTED_BY_PROTECTION_OR_SHA"
            )

    def test_pages_verification_bounded_timeout_when_locale_stays_stale(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-pages-timeout-") as td:
            wc = self._make_delta_worktree(pathlib.Path(td))
            # Also modify UK locale landing page while freezing it on Pages CDN
            (wc / "docs" / "uk" / "index.html").write_bytes(
                self.base_blobs["docs/uk/index.html"]
                + b"\n<!-- uk-sync-marker -->\n"
            )
            state = self._new_mock_state()
            state.pages_stale_paths = {"docs/uk/index.html"}
            clock = FakeClock()

            with self.assertRaises(sp.ShowcasePublishError) as ctx:
                sp.publish_showcase(
                    wc,
                    token=state.expected_token,
                    pages_timeout_seconds=12.0,
                    pages_poll_seconds=5.0,
                    pages_max_attempts=4,
                    run_static_checks=False,
                    transport=InMemoryTransport(state),
                    env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                    clock=clock,
                    sleeper=clock.sleep,
                )
            self.assertEqual(ctx.exception.code, "PAGES_DELIVERY_UNCONFIRMED")
            self.assertIn("docs/uk/index.html", ctx.exception.detail)
            # Bounded wait: 3 sleeps max (5s + 5s + 2s = 12s) -> never loops infinitely
            self.assertLessEqual(len(clock.sleeps), 3)
            self.assertAlmostEqual(sum(clock.sleeps), 12.0, places=3)

    def test_cli_loopback_http_end_to_end_and_secret_redaction(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pub-loopback-") as td:
            tpath = pathlib.Path(td)
            wc = self._make_delta_worktree(tpath)
            state = self._new_mock_state()

            class Handler(BaseHTTPRequestHandler):
                def do_GET(self) -> None:
                    self._dispatch("GET")

                def do_POST(self) -> None:
                    self._dispatch("POST")

                def do_PUT(self) -> None:
                    self._dispatch("PUT")

                def _dispatch(self, method: str) -> None:
                    length = int(self.headers.get("Content-Length", "0"))
                    raw_body = self.rfile.read(length) if length > 0 else None
                    hdrs = {k: v for k, v in self.headers.items()}
                    resp = state.handle(method, self.path, hdrs, raw_body)
                    self.send_response(resp.status)
                    for hk, hv in resp.headers.items():
                        self.send_header(hk, hv)
                    self.send_header("Content-Length", str(len(resp.body)))
                    self.end_headers()
                    self.wfile.write(resp.body)

                def log_message(self, fmt: str, *args: Any) -> None:
                    return

            server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base_http = f"http://127.0.0.1:{port}"
                receipt_file = tpath / "receipt.json"
                env = sp.sanitized_subprocess_env()
                env["GITHUB_REPOSITORY"] = sp.CANONICAL_REPO
                env["SHOWCASE_GITHUB_TOKEN"] = state.expected_token

                proc = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(REPO_ROOT / "tools" / "showcase_publish.py"),
                        "publish",
                        "--repo-root",
                        str(wc),
                        "--api-url",
                        base_http,
                        "--graphql-url",
                        f"{base_http}/graphql",
                        "--pages-base-url",
                        f"{base_http}/{sp.CANONICAL_REPO_NAME}",
                        "--allow-loopback-http",
                        "--output-receipt",
                        str(receipt_file),
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=env,
                    timeout=90,
                    check=False,
                )
                self.assertEqual(
                    proc.returncode,
                    0,
                    proc.stderr.decode("utf-8", errors="replace"),
                )
                out_text = proc.stdout.decode("utf-8")
                err_text = proc.stderr.decode("utf-8")
                self.assertNotIn(state.expected_token, out_text)
                self.assertNotIn(state.expected_token, err_text)
                saved = json.loads(receipt_file.read_text(encoding="utf-8"))
                self.assertNotIn(
                    state.expected_token, json.dumps(saved)
                )
                self.assertEqual(saved["status"], "published_and_verified")
                self.assertTrue(saved["pages_verification"]["pages_verified"])
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
