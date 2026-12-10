#!/usr/bin/env python3
"""Read-only preflight for tagging a release.

Checks that VERSION, CHANGELOG.md, the current branch and the remote agree
before you create and push the release tag. It never changes the repository.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def git(repo, *args):
  result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
  return result.returncode, result.stdout.strip(), result.stderr.strip()


def remote_sha(repo, remote, ref):
  """Return the commit a remote ref points to, '' if it is absent, None if unreachable."""
  code, out, _ = git(repo, "ls-remote", remote, ref, ref + "^{}")
  if code != 0:
    return None
  shas = {line.split()[1]: line.split()[0] for line in out.splitlines() if line.strip()}
  return shas.get(ref + "^{}") or shas.get(ref) or ""


def check(repo, branch, remote):
  """Return (tag, problems, notes)."""
  problems, notes = [], []
  version_file = repo / "VERSION"
  version = version_file.read_text(encoding="utf-8").strip() if version_file.is_file() else ""
  if not SEMVER.match(version):
    return "", [f"VERSION must look like X.Y.Z (found {version!r})."], notes
  tag = f"v{version}"
  notes.append(f"VERSION is {version}, so the tag must be {tag} (the leading 'v' is required).")

  changelog = repo / "CHANGELOG.md"
  text = changelog.read_text(encoding="utf-8") if changelog.is_file() else ""
  if not re.search(rf"^##\s+v?{re.escape(version)}\b", text, re.MULTILINE):
    problems.append(f"CHANGELOG.md has no '## {version}' heading.")

  code, current, err = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
  if code != 0:
    return tag, [f"Not a git repository or no commits yet: {err}"], notes
  if current != branch:
    problems.append(f"Current branch is '{current}', expected '{branch}'. Run: git switch {branch} && git pull")

  _, dirty, _ = git(repo, "status", "--porcelain", "--untracked-files=no")
  if dirty:
    problems.append("Working tree has uncommitted changes to tracked files. Commit or stash them first.")

  _, head, _ = git(repo, "rev-parse", "HEAD")
  remote_main = remote_sha(repo, remote, f"refs/heads/{branch}")
  if remote_main is None:
    problems.append(f"Cannot reach remote '{remote}'. Check your network and GitHub credentials.")
  elif remote_main != head:
    problems.append(
      f"HEAD ({head[:7]}) is not '{remote}/{branch}' ({(remote_main or 'missing')[:7]}). "
      f"Merge the release PR, then run: git pull   (or push your commits first)."
    )

  code, local_tag, _ = git(repo, "rev-parse", "-q", "--verify", f"refs/tags/{tag}^{{commit}}")
  if code == 0 and local_tag != head:
    problems.append(
      f"Local tag {tag} points at {local_tag[:7]}, not HEAD ({head[:7]}). "
      f"Recreate it: git tag -d {tag} && git tag {tag}"
    )
  published = remote_sha(repo, remote, f"refs/tags/{tag}")
  if published:
    problems.append(
      f"Tag {tag} already exists on '{remote}' ({published[:7]}). Pushing it again will not "
      f"re-run the release. See 'Troubleshooting' in REPOSITORY_GUIDE.md."
    )
  elif remote_main is not None:
    notes.append(f"Tag {tag} is not on '{remote}' yet.")
  return tag, problems, notes


def main():
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("--repo-dir", default=str(ROOT), help="Repository to check (default: this repository).")
  parser.add_argument("--branch", default="main", help="Release branch (default: main).")
  parser.add_argument("--remote", default="origin", help="Remote name (default: origin).")
  args = parser.parse_args()

  repo = Path(args.repo_dir).resolve()
  rule = "=" * 68
  print(rule)
  print(f" Agentic SDLC Starter Kit | release_check.py")
  print(" Read-only preflight before tagging a release")
  print(f" Repository: {repo}  (branch {args.branch}, remote {args.remote})")
  print(rule)
  print("Checking VERSION, CHANGELOG, branch, remote and tag state ...")
  tag, problems, notes = check(repo, args.branch, args.remote)
  for note in notes:
    print(f"INFO  {note}")
  for problem in problems:
    print(f"FAIL  {problem}")
  if problems:
    print(f"\nRESULT: NOT READY - {len(problems)} problem(s). Fix the items above and run this check again.")
    return 1
  print(f"\nRESULT: READY - nothing blocks tagging {tag}.")
  print(f"READY. Next commands:\n  git tag {tag}\n  git push {args.remote} {tag}")
  print(f"Then verify:\n  git ls-remote --tags {args.remote} {tag}\n  gh run list --workflow release.yml --limit 1\n  gh release view {tag}")
  return 0


if __name__ == "__main__":
  sys.exit(main())
