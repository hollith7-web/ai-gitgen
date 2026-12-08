"""Collect Git status and diff, then prepare a bounded request context."""

import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


class GitError(Exception):
    pass


@dataclass(frozen=True)
class Change:
    code: str
    path: str

    @property
    def staged(self) -> bool:
        # Unmerged entries have conflict stages but no resolved index entry.
        if self.code in {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}:
            return False
        return self.code != "??" and self.code[0] != " "


@dataclass(frozen=True)
class Context:
    data: dict
    diff_lines: int
    excluded_files: int
    omitted_files: int
    clipped_diff: bool


DIFF_FLAGS = (
    "--no-color", "--no-ext-diff", "--no-textconv", "--no-relative",
    "--no-renames", "--ignore-submodules=none", "--submodule=short", "-U3",
)
SECRET_PATTERN = re.compile(
    r"\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9_]{20,}|"
    r"github_pat_[A-Za-z0-9_]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{10,})\b"
    r"|\bBearer[ \t]+[A-Za-z0-9_.~+/-]{8,}=*",
    re.IGNORECASE,
)
ASSIGNMENT_PATTERN = re.compile(
    r"(\b[\w-]*(?:api[_-]?key|access[_-]?token|auth[_-]?token|"
    r"client[_-]?secret|password|passwd|secret|token)[\w-]*[\"']?[ \t]*[:=][ \t]*)"
    # Consume escapes inside quoted values; redact to end of line if unclosed.
    r"""(?:"(?:\\[^\r\n]|[^"\\\r\n])*(?:"|(?=\r?$))"""
    r"""|'(?:\\[^\r\n]|[^'\\\r\n])*(?:'|(?=\r?$))|[^\s,;#}\]]+)""",
    re.IGNORECASE | re.MULTILINE,
)
EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
PHONE_PATTERN = re.compile(r"(?<!\w)(?:\+82[- .]?(?:0)?|0)1[016789][- .]?\d{3,4}[- .]?\d{4}(?!\w)")
URL_CREDENTIALS = re.compile(r"(\b[a-z][a-z0-9+.-]*://)[^/@\s:]+:[^/@\s]+@", re.IGNORECASE)
PRIVATE_KEY_PATTERN = re.compile(r"-----\s*(?:BEGIN|END) [A-Z0-9 ]*PRIVATE KEY-----")
TERMINAL_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")


def git(*args: str, valid_codes: tuple[int, ...] = (0,)) -> str:
    env = os.environ.copy()
    env.pop("AI_API_KEY", None)
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false",
             "-c", "core.quotePath=false", *args],
            capture_output=True, timeout=30, env=env,
        )
    except FileNotFoundError as exc:
        raise GitError("Git 실행 파일을 찾을 수 없습니다. Git 설치와 PATH를 확인하세요.") from exc
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GitError(f"git {args[0]} 실행 실패 또는 시간 초과") from exc
    if result.returncode not in valid_codes:
        if args[0] == "rev-parse":
            raise GitError("Git 작업 트리를 찾을 수 없습니다. 저장소 루트에서 실행하세요.")
        raise GitError(f"git {args[0]} 실행 실패 (종료 코드 {result.returncode})")
    return result.stdout.decode("utf-8", errors="surrogateescape")


def read_status() -> tuple[str, list[Change]]:
    root = git("rev-parse", "--show-toplevel").rstrip("\r\n")
    if Path(root).resolve() != Path.cwd().resolve():
        raise GitError("Git 저장소의 루트 디렉터리에서 실행하세요.")
    status = git("status", "--porcelain=v1", "--branch", "-z", "--no-renames",
                 "--untracked-files=all", "--ignore-submodules=none")
    branch_entry, *entries = status.rstrip("\0").split("\0")
    branch = branch_entry.removeprefix("## ")
    if branch.startswith("No commits yet on "):
        branch = branch.removeprefix("No commits yet on ")
    branch = branch.split("...", 1)[0]
    return branch, [Change(entry[:2], entry[3:]) for entry in entries if entry]


def excluded_path(path: str) -> bool:
    parts = [part.lower() for part in PurePosixPath(path).parts]
    name = parts[-1]
    return (
        any(part in {".ssh", ".aws", ".secrets", "secrets"} for part in parts[:-1])
        or name.startswith((".env", "id_rsa", "id_ed25519"))
        or name in {".npmrc", ".netrc", ".pypirc", "credentials", "credentials.json",
                    "secrets.json", "secrets.yml", "secrets.yaml", "kubeconfig"}
        or name.endswith((".pem", ".key", ".p12", ".pfx", ".jks", ".kdbx"))
    )


def sanitize(text: str, api_key: str, safe_mode: bool) -> str:
    if PRIVATE_KEY_PATTERN.search(text):
        return "[REDACTED PRIVATE KEY]"
    text = text.encode("utf-8", errors="backslashreplace").decode("utf-8")
    text = TERMINAL_CONTROL.sub("", text)
    if api_key:
        text = text.replace(api_key, "[REDACTED]")
    text = ASSIGNMENT_PATTERN.sub(r"\1[REDACTED]", text)
    text = SECRET_PATTERN.sub("[REDACTED]", text)
    text = URL_CREDENTIALS.sub(r"\1[REDACTED]@", text)
    if safe_mode:
        text = EMAIL_PATTERN.sub("[EMAIL]", text)
        text = PHONE_PATTERN.sub("[PHONE]", text)
    return text


def file_diffs(change: Change, scope: str) -> list[tuple[str, str]]:
    if change.code == "??":
        path = Path(change.path)
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(Path.cwd()):
            return []
        # /dev/null is also understood by Git for Windows. Exit 1 means a patch exists.
        diff = git("diff", "--no-index", *DIFF_FLAGS, "--", "/dev/null", f"./{change.path}",
                   valid_codes=(0, 1))
        return [("untracked", diff)]

    pathspec = f":(top,literal){change.path}"
    diffs = []
    if change.staged:
        diffs.append(("staged", git("diff", "--cached", *DIFF_FLAGS, "--", pathspec)))
    if scope == "all" and change.code[1] != " ":
        diffs.append(("unstaged", git("diff", *DIFF_FLAGS, "--", pathspec)))
    return diffs


def build_context(branch: str, changes: list[Change], scope: str, background: str,
                  api_key: str, safe_mode: bool, max_files: int, max_lines: int) -> Context:
    sendable = [change for change in changes if not excluded_path(change.path)]
    files = []
    diff_lines = 0
    clipped_diff = False
    chars_left = 24_000 if safe_mode else 60_000
    excluded_files = len(changes) - len(sendable)
    omitted_files = 0
    for index, change in enumerate(sendable):
        if len(files) == max_files:
            omitted_files = len(sendable) - index
            break
        diffs = file_diffs(change, scope)
        if any(PRIVATE_KEY_PATTERN.search(patch) for _, patch in diffs):
            excluded_files += 1
            continue
        patches = []
        for kind, patch in diffs:
            lines = sanitize(patch, api_key, safe_mode).splitlines()
            kept = []
            for line in lines:
                if diff_lines >= max_lines or len(line) + 1 > chars_left:
                    break
                kept.append(line)
                chars_left -= len(line) + 1
                diff_lines += 1
            clipped_diff |= len(kept) < len(lines)
            if kept:
                patches.append({"kind": kind, "text": "\n".join(kept)})
        display_path = sanitize(change.path, api_key, safe_mode)
        status = change.code[0] + " " if scope == "staged" else change.code
        files.append({"status": status, "path": display_path, "patches": patches})
    data = {
        "branch": sanitize(branch, api_key, safe_mode),
        "scope": scope,
        "background": sanitize(background, api_key, safe_mode),
        "files": files,
        "excluded_files": excluded_files,
        "omitted_files": omitted_files,
        "diff_truncated": clipped_diff,
    }
    return Context(data, diff_lines, excluded_files, omitted_files, clipped_diff)
