"""Check exact staged content or a committed range, returning paths only."""
import re
import subprocess
import sys
from pathlib import Path
from pathlib import PurePosixPath

SENSITIVE_PATTERN = re.compile(
    rb"-----BEGIN (?:[A-Z ]*PRIVATE KEY|CERTIFICATE)-----|(?:ssr?|trojan|vless|vmess|hysteria2)://"
    rb"|(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{25,}|AKIA[A-Z0-9]{16}"
    rb"|https?://[^\s/]+:[^\s/]+@|[?&](?:token|access_token|signature|authkey|api_key|key|password)=[^&\s]{5,}"
    rb"|(?im:^[ \t]*[\"']?(?:cookie|authorization|ca-p12|ca-passphrase|password|access_token|secret|api_key)[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9+/_.=-]{5,})",
    re.I,
)


def check(path, data):
    name = PurePosixPath(path)
    if name.parts[0] in {"audit-input", ".audit-cache", "plugins", "scripts"}:
        raise ValueError("private or protected path: " + path)
    if name.suffix.lower() in {".p12", ".pem", ".key", ".blob", ".exe", ".env"} or b"\0" in data:
        raise ValueError("unreviewed binary or key: " + path)
    if SENSITIVE_PATTERN.search(data):
        raise ValueError("possible secret: " + path)


def git(*args):
    return subprocess.check_output(["git", *args])


if __name__ == "__main__":
    committed = "--branch" in sys.argv
    args = ["ca4d932d7e9e27f91b66422824d5e8ec42849103", "HEAD"] if committed else ["--cached"]
    paths = git("diff", *args, "--diff-filter=ACMRT", "--name-only", "-z", "--no-renames")
    checked = 0
    for raw in paths.split(b"\0"):
        if raw:
            path = raw.decode("utf8")
            check(path, git("show", ("HEAD:" if committed else ":") + path))
            checked += 1
    if not committed:
        for folder in ("audit", "configs", "reviewed", "candidates"):
            for path in Path(folder).rglob("*"):
                if path.is_file():
                    check(path.as_posix(), path.read_bytes())
    print("Checked", checked, "changed files")
