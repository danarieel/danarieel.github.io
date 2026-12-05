"""Scan the repository and Git history for secrets and unsafe artifacts."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from pypdf import PdfReader
from pypdf.errors import PdfReadError

ROOT: Final[Path] = Path(__file__).resolve().parents[1]
SENSITIVE_SUFFIXES: Final[frozenset[str]] = frozenset(
    {
        ".pem",
        ".key",
        ".p12",
        ".pfx",
        ".sqlite",
        ".sqlite3",
        ".db",
        ".sql",
        ".dump",
        ".bak",
        ".log",
        ".csv",
        ".jsonl",
        ".zip",
        ".tar",
        ".gz",
        ".7z",
        ".rar",
    }
)
SENSITIVE_DIRECTORY_NAMES: Final[frozenset[str]] = frozenset(
    {
        "dumps",
        "exports",
        "backups",
        "private",
        "credentials",
        ".ssh",
        ".aws",
        ".kube",
        ".docker",
    }
)
SENSITIVE_FILE_NAMES: Final[frozenset[str]] = frozenset(
    {
        ".netrc",
        ".npmrc",
        ".pypirc",
        "id_rsa",
        "id_dsa",
        "id_ecdsa",
        "id_ed25519",
        "id_ed25519_sk",
    }
)
SENSITIVE_EXPORT_NAME: Final[re.Pattern[str]] = re.compile(
    r"(?i)(?:chatgpt|claude|grok|conversation|messages|dump|export|backup)"
    r".*\.(?:json|zip|html|txt|tar|gz|7z|rar|pdf)$"
)


@dataclass(frozen=True)
class SecretRule:
    """A named regular expression used to identify likely credentials."""

    name: str
    pattern: re.Pattern[str]


SECRET_RULES: Final[tuple[SecretRule, ...]] = (
    SecretRule(
        "private-key",
        re.compile(r"-{5}BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-{5}"),
    ),
    SecretRule(
        "github-token",
        re.compile(r"\bgh" + r"[pousr]_[A-Za-z0-9_]{20,}\b"),
    ),
    SecretRule(
        "github-fine-grained-token",
        re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    ),
    SecretRule(
        "gitlab-token",
        re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b"),
    ),
    SecretRule(
        "npm-token",
        re.compile(r"\bnpm_[A-Za-z0-9]{36}\b"),
    ),
    SecretRule(
        "stripe-secret-key",
        re.compile(r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{20,}\b"),
    ),
    SecretRule(
        "aws-access-key",
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    ),
    SecretRule(
        "slack-token",
        re.compile(r"\bxox" + r"[baprs]-[A-Za-z0-9-]{15,}\b"),
    ),
    SecretRule(
        "telegram-bot-token",
        re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"),
    ),
    SecretRule(
        "known-api-key-assignment",
        re.compile(
            r"""(?i)\b(?:OPENAI_API_KEY|ANTHROPIC_API_KEY|DEEPSEEK_API_KEY|"""
            r"""GROK_API_KEY|TELEGRAM_BOT_TOKEN)\s*=\s*["']?[A-Za-z0-9_./+=-]{20,}"""
        ),
    ),
    SecretRule(
        "generic-credential-assignment",
        re.compile(
            r"""(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|"""
            r"""password|secret|token)\s*[:=]\s*"""
            r"""(?:["'][^"'\r\n]{12,}["']|[A-Za-z0-9_./+=-]{20,})"""
            r"""(?![A-Za-z0-9_./+=-])"""
        ),
    ),
    SecretRule(
        "bearer-token",
        re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{20,}"),
    ),
    SecretRule(
        "google-api-key",
        re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ),
    SecretRule(
        "credentialed-database-url",
        re.compile(
            r"(?i)\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?)://"
            r"[^/\s:@]+:[^/\s@]+@"
        ),
    ),
)


@dataclass(frozen=True)
class Finding:
    """A redacted security finding; secret values are never stored."""

    location: str
    rule: str


def scan_text(content: str) -> list[str]:
    """Return matching rule names without exposing matched values."""
    return [
        rule.name
        for rule in SECRET_RULES
        if rule.pattern.search(content)
    ]


def _run_git(*arguments: str) -> str:
    """Run a Git command and return stdout."""
    try:
        result = subprocess.run(
            ["git", *arguments],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError as error:
        raise RuntimeError("Git is required for repository security checks.") from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"Git command failed: {' '.join(arguments)}"
        ) from error

    return result.stdout


def _is_sensitive_path(relative_path: Path) -> bool:
    """Identify likely secret, dump, database, or backup artifacts by path."""
    if relative_path.name == ".env" or (
        relative_path.name.startswith(".env.")
        and relative_path.name != ".env.example"
    ):
        return True

    if relative_path.name.lower() in SENSITIVE_FILE_NAMES:
        return True

    if relative_path.suffix.lower() in SENSITIVE_SUFFIXES:
        return True
    if SENSITIVE_EXPORT_NAME.search(relative_path.name):
        return True

    return any(
        part.lower() in SENSITIVE_DIRECTORY_NAMES
        for part in relative_path.parts
    )


def _tracked_and_untracked_files() -> list[Path]:
    """List Git-tracked and non-ignored untracked files."""
    output = _run_git(
        "ls-files",
        "--cached",
        "--others",
        "--exclude-standard",
    )
    return [
        ROOT / Path(line)
        for line in output.splitlines()
        if line.strip()
    ]


def _scan_file(path: Path) -> list[Finding]:
    """Scan one text or PDF file and return redacted findings."""
    relative_path = path.relative_to(ROOT)
    findings: list[Finding] = []

    if _is_sensitive_path(relative_path):
        findings.append(Finding(str(relative_path), "sensitive-artifact-path"))
        return findings

    if not path.is_file() or path.is_symlink():
        return findings

    try:
        raw_content = path.read_bytes()
    except OSError:
        findings.append(Finding(str(relative_path), "unreadable-file"))
        return findings

    if path.suffix.lower() == ".pdf":
        try:
            pdf_text = "\n".join(
                page.extract_text() or ""
                for page in PdfReader(str(path)).pages
            )
        except (OSError, PdfReadError, ValueError):
            findings.append(Finding(str(relative_path), "unreadable-pdf"))
            return findings
        for rule_name in scan_text(pdf_text):
            findings.append(Finding(str(relative_path), rule_name))
        return findings

    if b"\x00" in raw_content:
        return findings

    try:
        content = raw_content.decode("utf-8")
    except UnicodeDecodeError:
        return findings

    for line_number, line in enumerate(content.splitlines(), start=1):
        for rule_name in scan_text(line):
            findings.append(
                Finding(f"{relative_path}:{line_number}", rule_name)
            )

    return findings


def _scan_history() -> list[Finding]:
    """Scan added text lines from all reachable Git commits."""
    patch = _run_git(
        "log",
        "--all",
        "--format=",
        "--patch",
        "--no-ext-diff",
        "-U0",
        "--",
        ".",
        ":!*.pdf",
    )
    findings: list[Finding] = []
    current_path = "unknown"
    current_line = 0

    for line in patch.splitlines():
        if line.startswith("+++ b/"):
            current_path = line[6:]
            continue

        if line.startswith("@@"):
            match = re.search(r"\+(\d+)", line)
            if match:
                current_line = int(match.group(1))
            continue

        if line.startswith("+") and not line.startswith("+++"):
            for rule_name in scan_text(line[1:]):
                findings.append(
                    Finding(
                        f"history:{current_path}:{current_line}",
                        rule_name,
                    )
                )
            current_line += 1
        elif line.startswith(" "):
            current_line += 1

    return findings


def audit_repository(include_history: bool) -> list[Finding]:
    """Scan current repository files and optionally all reachable history."""
    findings: list[Finding] = []

    for path in _tracked_and_untracked_files():
        findings.extend(_scan_file(path))

    if include_history:
        findings.extend(_scan_history())

    return findings


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(
        description="Scan repository files for secrets and unsafe artifacts."
    )
    parser.add_argument(
        "--history",
        action="store_true",
        help="Scan added text lines in all reachable Git history.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the security scan and print only redacted findings."""
    args = parse_args(argv)

    try:
        findings = audit_repository(include_history=args.history)
    except RuntimeError as error:
        print(f"Security audit failed: {error}", file=sys.stderr)
        return 2

    if findings:
        for finding in findings:
            print(f"FAIL {finding.location} [{finding.rule}]")
        print(f"Security audit found {len(findings)} issue(s).", file=sys.stderr)
        return 1

    scope = "working tree and Git history" if args.history else "working tree"
    print(f"Security audit passed: no configured secret patterns in {scope}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
