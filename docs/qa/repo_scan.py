"""Privacy and secrets scan of the repository for the T18 check and the secrets gate.

Usage, from the repository root:
    python docs/qa/repo_scan.py                 # tracked files and full history
    python docs/qa/repo_scan.py --range origin/main...HEAD   # one PR only

It reports file paths, commit ids and pattern names only. Matched values are never printed,
so the output can be pasted into docs/qa/release-check.md. Exit code 1 means something needs
a human look; it is not proof of a leak (for example, a test may contain a fake key).
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from collections import defaultdict

MEDIA = re.compile(r"\.(wav|mp3|m4a|flac|ogg|opus|webm|mp4|mov|aac|amr|3gp)$", re.I)
WEIGHTS = re.compile(r"\.(gguf|safetensors|onnx|pt|pth|ckpt|bin)$", re.I)
DATA = re.compile(r"(^|/)(data|models)/|\.(sqlite3?|db|db-wal|db-shm)$", re.I)
SECRET_FILES = re.compile(
    r"(^|/)(\.env(\..+)?|id_rsa|id_ed25519|.*\.pem|.*\.key|credentials\.json)$", re.I)
PATTERNS = {
    "AWS access key id": re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    "AWS secret key assignment": re.compile(r"aws_secret_access_key\s*[=:]\s*\S{20,}", re.I),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b"),
    "OpenAI or Anthropic key": re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{20,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    "Slack token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    "Hugging Face token": re.compile(r"\bhf_[A-Za-z0-9]{30,}\b"),
    "Private key block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "Password assignment": re.compile(
        r"(password|passwd|secret)\s*[=:]\s*['\"][^'\"\s]{8,}['\"]", re.I),
    "AWS account id (12 digits near 'account')": re.compile(r"account[^\n]{0,20}\b\d{12}\b", re.I),
    "Personal email (gmail, yahoo, outlook, hotmail)": re.compile(
        r"[A-Za-z0-9._%+-]+@(gmail|yahoo|outlook|hotmail)\.com", re.I),
    # A real user name after Users (an example such as C:\Users\... is not flagged).
    "User home path": re.compile(
        r"[A-Za-z]:\\\\?Users\\\\?[A-Za-z0-9][^\\\s]*|/Users/[a-z0-9][a-z0-9_.-]*/", re.I),
}


GIT = shutil.which("git")


def git(*args: str) -> str:
    if GIT is None:
        raise SystemExit("git is not on PATH")
    return subprocess.run([GIT, *args], check=True, capture_output=True, text=True,  # noqa: S603
                          encoding="utf-8", errors="replace").stdout


def path_kind(path: str) -> str | None:
    for name, rx in (("audio or video", MEDIA), ("model weights", WEIGHTS),
                     ("data or database", DATA), ("secret file", SECRET_FILES)):
        if rx.search(path):
            return name
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--range", help="limit history to a revision range, e.g. origin/main...HEAD")
    args = ap.parse_args()
    revs = [args.range] if args.range else ["--all"]
    findings = 0

    print("## Tracked files at HEAD")
    tracked = git("ls-files").splitlines()
    flagged = [(p, k) for p in tracked if (k := path_kind(p))]
    print(f"{len(tracked)} files; flagged: {len(flagged)}")
    for p, k in flagged:
        print(f"- {k}: {p}")
    findings += len(flagged)

    print("\n## Files ever added in history (" + (args.range or "all refs") + ")")
    added = git("log", *revs, "--diff-filter=A", "--name-only", "--format=")
    ever = sorted({p for p in added.splitlines() if p and path_kind(p)})
    print(f"flagged: {len(ever)}")
    for p in ever:
        print(f"- {path_kind(p)}: {p}")
    findings += len(ever)

    print("\n## Added lines matching secret or personal-data patterns")
    hits: dict[tuple[str, str], set[str]] = defaultdict(set)
    commit = path = ""
    for line in git("log", *revs, "-p", "--no-color", "--format=commit %h").splitlines():
        if line.startswith("commit "):
            commit = line.split()[1]
        elif line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("+") and not line.startswith("+++"):
            for name, rx in PATTERNS.items():
                if rx.search(line):
                    hits[(name, path)].add(commit)
    print(f"flagged pattern/file pairs: {len(hits)}")
    for (name, p), commits in sorted(hits.items()):
        print(f"- {name}: {p} (commits {', '.join(sorted(commits)[:5])}"
              f"{' …' if len(commits) > 5 else ''})")
    findings += len(hits)

    print("\n## Commit author emails")
    emails = git("log", *revs, "--format=%ae").splitlines()
    noreply = sum(e.endswith("users.noreply.github.com") or e == "noreply@github.com"
                  for e in emails)
    print(f"{len(emails)} commits: {noreply} use a GitHub noreply address, "
          f"{len(emails) - noreply} use another address (not printed; history cannot be changed "
          "without a force-push, so this is information for T19, not a fix)")

    print(f"\nRESULT: {findings} item(s) to look at" if findings else "\nRESULT: nothing flagged")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
