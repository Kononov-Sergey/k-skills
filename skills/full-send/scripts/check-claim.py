"""Check Git-visible writes from a recorded base SHA against literal claim paths."""
import argparse
import os
import re
import subprocess
import sys


def claim_path(value):
    if any(part in ("", ".", "..") for part in value.removesuffix("/").split("/")):
        raise argparse.ArgumentTypeError("use a repo-relative file or directory ending in /")
    return value


def matches(path, entries):
    return any(path.startswith(item) if item.endswith("/") else path == item for item in entries)


def git(*args):
    return subprocess.check_output(["git", *args])


def changed_paths(base):
    # Disable rename detection so a move always needs both grants.
    flags = ("--name-only", "--no-renames", "--ignore-submodules=none", "-z")
    diff = git("diff", *flags, base, "HEAD", "--")
    # A net diff can hide a write reverted later in the same handoff.
    history = git("log", "--format=", "--no-show-signature", *flags, f"{base}..HEAD", "--")
    status = git("status", "--porcelain=v1", "--no-renames", "--untracked-files=all",
                 "--ignore-submodules=none", "-z")
    names = {row[3:] for row in status.split(b"\0") if row}
    names.update(row for row in (diff + history).split(b"\0") if row)
    return sorted(map(os.fsdecode, names))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="full base commit SHA")
    parser.add_argument("--allow", action="append", required=True, type=claim_path)
    parser.add_argument("--freeze", action="append", default=[], type=claim_path)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-fA-F0-9]{40}(?:[a-fA-F0-9]{24})?", args.base):
        parser.error("expected a full base commit SHA")
    try:
        if git("rev-parse", "--show-prefix").strip():
            parser.error("run from the worktree root")
        git("merge-base", "--is-ancestor", args.base, "HEAD")
        paths = changed_paths(args.base)
    except (OSError, subprocess.CalledProcessError) as error:
        parser.error(f"cannot verify base or changes: {error}")

    failed = False
    for path in paths:
        if matches(path, args.freeze) or not matches(path, args.allow):
            print(f"outside write claim: {path!r}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
