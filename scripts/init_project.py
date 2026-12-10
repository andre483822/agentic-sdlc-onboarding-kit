#!/usr/bin/env python3
"""Initialize an adopting project from template/ with safe defaults.

This script is intentionally offline and stdlib-only.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "template"

ALLOWED_TRACKERS = {"jira", "github", "tickets"}
ALLOWED_CODE_HOSTS = {"github", "gitlab"}
PLAN_MODES = {"human_review_required", "pre_authorised_execution"}
EXISTING_REPO_MODES = {"merge", "overwrite"}
OVERWRITE_CONFIRM_TOKEN = "OVERWRITE_EXISTING_FILES"


@dataclass
class InitConfig:
    target_dir: Path
    project_name: str
    tracker: str
    code_host: str
    repository_url: str
    protected_branch: str
    approved_tool_model: str
    data_classification: str
    build_command: str
    test_command: str
    lint_command: str
    security_command: str
    plan_path: str
    design_path: str
    human_ready_approver: str
    human_reviewer: str
    security_contact: str
    permitted_task_classes: List[str]
    plan_review_mode: str
    plan_authoriser: str | None
    plan_authorisation_evidence: str | None
    pre_authorised_categories: List[str]
    existing_repo_mode: str
    confirm_overwrite_existing: str | None
    dry_run: bool
    output: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize a project from template/ safely")
    parser.add_argument("--target-dir", help="Target directory for initialized project")
    parser.add_argument("--config", help="Path to JSON config file")
    parser.add_argument("--interactive", action="store_true", help="Prompt for missing fields")

    parser.add_argument("--project-name")
    parser.add_argument("--tracker", choices=sorted(ALLOWED_TRACKERS))
    parser.add_argument("--code-host", choices=sorted(ALLOWED_CODE_HOSTS))
    parser.add_argument("--repository-url")
    parser.add_argument("--protected-branch")
    parser.add_argument("--approved-tool-model")
    parser.add_argument("--data-classification")
    parser.add_argument("--build-command")
    parser.add_argument("--test-command")
    parser.add_argument("--lint-command", default="not_configured")
    parser.add_argument("--security-command", default="not_configured")
    parser.add_argument("--plan-path", default="docs/plans/")
    parser.add_argument("--design-path", default="docs/designs/")
    parser.add_argument("--human-ready-approver")
    parser.add_argument("--human-reviewer")
    parser.add_argument("--security-contact")
    parser.add_argument("--permitted-task-classes", help="Comma-separated task classes")
    parser.add_argument("--plan-review-mode", choices=sorted(PLAN_MODES), default="human_review_required")
    parser.add_argument("--plan-authoriser")
    parser.add_argument("--plan-authorisation-evidence")
    parser.add_argument("--pre-authorised-categories", help="Comma-separated categories")
    parser.add_argument(
        "--existing-repo-mode",
        choices=sorted(EXISTING_REPO_MODES),
        default="merge",
        help="When target directory is non-empty: merge (safe) or overwrite (destructive)",
    )
    parser.add_argument(
        "--confirm-overwrite-existing",
        help=(
            "Required when using --existing-repo-mode overwrite. "
            f"Must be exactly: {OVERWRITE_CONFIRM_TOKEN}"
        ),
    )

    parser.add_argument("--dry-run", action="store_true", help="Preview actions without writing files")
    parser.add_argument("--output", choices=["text", "json"], default="text")
    return parser.parse_args()


def load_config(path: str | None) -> Dict[str, object]:
    if not path:
        return {}
    config_path = Path(path).resolve()
    try:
        raw = config_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot read config file: {exc}") from exc
    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise ValueError(f"invalid JSON config: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("config must be a JSON object")
    return data


def choose(cli_value: object, cfg: Dict[str, object], key: str) -> object:
    if cli_value is not None:
        return cli_value
    return cfg.get(key)


def prompt_if_needed(value: object, prompt_text: str) -> str:
    if isinstance(value, str) and value.strip():
        return value.strip()
    response = input(f"{prompt_text}: ").strip()
    return response


def split_csv(value: object) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    return []


def validate_url(value: str) -> bool:
    if value.startswith("git@") and ":" in value:
        return True
    parsed = urlparse(value)
    if parsed.scheme in {"http", "https", "ssh"} and parsed.netloc:
        return True
    return False


def validate_target(target: Path) -> List[str]:
    errors: List[str] = []
    target = target.resolve()
    repo_root = ROOT.resolve()

    if target in {Path("/").resolve(), Path.home().resolve()}:
        errors.append("target path is unsafe (root or home directory)")

    # Prevent writes into the maintainer repository.
    if target == repo_root or repo_root in target.parents:
        errors.append("target directory must be outside the maintainer repository")

    if target.exists() and not target.is_dir():
        errors.append("target path exists and is not a directory")

    if not target.exists() and not target.parent.exists():
        errors.append("target parent directory does not exist")

    return errors


def target_has_contents(target: Path) -> bool:
    if not target.exists() or not target.is_dir():
        return False
    return any(target.iterdir())


def require_str(name: str, value: str | None, errors: List[str]) -> str:
    if not value:
        errors.append(f"missing required input: {name}")
        return ""
    return value.strip()


def build_config(args: argparse.Namespace, cfg: Dict[str, object]) -> InitConfig:
    interactive = bool(args.interactive)
    errors: List[str] = []

    def get_required(field: str, prompt_text: str) -> str:
        selected = choose(getattr(args, field), cfg, field.replace("_", "-"))
        if selected is None:
            selected = choose(getattr(args, field), cfg, field)
        if interactive:
            selected = prompt_if_needed(selected, prompt_text)
        if selected is None:
            selected = ""
        return require_str(field, str(selected).strip(), errors)

    target_raw = choose(args.target_dir, cfg, "target_dir")
    if target_raw is None and interactive:
        target_raw = prompt_if_needed(None, "target directory")
    target_str = require_str("target_dir", str(target_raw).strip() if target_raw else "", errors)

    project_name = get_required("project_name", "project name")
    tracker = get_required("tracker", "tracker (jira|github|tickets)").lower()
    code_host = get_required("code_host", "code host (github|gitlab)").lower()
    repository_url = get_required("repository_url", "repository URL")
    protected_branch = get_required("protected_branch", "protected base branch")
    approved_tool_model = get_required("approved_tool_model", "approved tool/model")
    data_classification = get_required("data_classification", "data classification")
    build_command = get_required("build_command", "build command")
    test_command = get_required("test_command", "test command")
    human_ready_approver = get_required("human_ready_approver", "human Product/BA readiness approver")
    human_reviewer = get_required("human_reviewer", "human engineering reviewer")
    security_contact = get_required("security_contact", "security contact")

    lint_command = str(choose(args.lint_command, cfg, "lint_command") or "not_configured").strip()
    security_command = str(choose(args.security_command, cfg, "security_command") or "not_configured").strip()
    plan_path = str(choose(args.plan_path, cfg, "plan_path") or "docs/plans/").strip()
    design_path = str(choose(args.design_path, cfg, "design_path") or "docs/designs/").strip()

    permitted_task_classes = split_csv(choose(args.permitted_task_classes, cfg, "permitted_task_classes"))
    if not permitted_task_classes and interactive:
        permitted_task_classes = split_csv(prompt_if_needed(None, "permitted task classes (comma-separated)"))
    if not permitted_task_classes:
        errors.append("missing required input: permitted_task_classes")

    plan_review_mode = str(choose(args.plan_review_mode, cfg, "plan_review_mode") or "human_review_required").strip()
    plan_authoriser = choose(args.plan_authoriser, cfg, "plan_authoriser")
    plan_authorisation_evidence = choose(args.plan_authorisation_evidence, cfg, "plan_authorisation_evidence")
    pre_authorised_categories = split_csv(choose(args.pre_authorised_categories, cfg, "pre_authorised_categories"))
    existing_repo_mode = str(choose(args.existing_repo_mode, cfg, "existing_repo_mode") or "merge").strip()
    confirm_overwrite_existing = choose(args.confirm_overwrite_existing, cfg, "confirm_overwrite_existing")

    if interactive and plan_review_mode == "pre_authorised_execution":
        if not plan_authoriser:
            plan_authoriser = prompt_if_needed(None, "plan pre-authorisation named human authoriser")
        if not plan_authorisation_evidence:
            plan_authorisation_evidence = prompt_if_needed(None, "plan pre-authorisation evidence")
        if not pre_authorised_categories:
            pre_authorised_categories = split_csv(
                prompt_if_needed(None, "pre-authorised categories (comma-separated)")
            )

    if tracker not in ALLOWED_TRACKERS:
        errors.append("tracker must be one of: jira, github, tickets")
    if code_host not in ALLOWED_CODE_HOSTS:
        errors.append("code_host must be one of: github, gitlab")
    if plan_review_mode not in PLAN_MODES:
        errors.append("plan_review_mode must be human_review_required or pre_authorised_execution")
    if not validate_url(repository_url):
        errors.append("repository_url must be a valid https/http/ssh URL or git@... form")

    if plan_review_mode == "pre_authorised_execution":
        if not str(plan_authoriser or "").strip():
            errors.append("pre_authorised_execution requires plan_authoriser")
        if not str(plan_authorisation_evidence or "").strip():
            errors.append("pre_authorised_execution requires plan_authorisation_evidence")
        if not pre_authorised_categories:
            errors.append("pre_authorised_execution requires pre_authorised_categories")
    else:
        # Fail-safe default; never infer bypass.
        plan_authoriser = None
        plan_authorisation_evidence = None
        pre_authorised_categories = []

    if existing_repo_mode not in EXISTING_REPO_MODES:
        errors.append("existing_repo_mode must be one of: merge, overwrite")

    if existing_repo_mode == "overwrite":
        if str(confirm_overwrite_existing or "").strip() != OVERWRITE_CONFIRM_TOKEN:
            errors.append(
                "overwrite mode requires --confirm-overwrite-existing "
                f"{OVERWRITE_CONFIRM_TOKEN}"
            )

    if target_str:
        target_dir = Path(target_str).expanduser().resolve()
        errors.extend(validate_target(target_dir))
    else:
        target_dir = Path(".").resolve()

    if errors:
        raise ValueError("\n".join(errors))

    return InitConfig(
        target_dir=target_dir,
        project_name=project_name,
        tracker=tracker,
        code_host=code_host,
        repository_url=repository_url,
        protected_branch=protected_branch,
        approved_tool_model=approved_tool_model,
        data_classification=data_classification,
        build_command=build_command,
        test_command=test_command,
        lint_command=lint_command or "not_configured",
        security_command=security_command or "not_configured",
        plan_path=plan_path,
        design_path=design_path,
        human_ready_approver=human_ready_approver,
        human_reviewer=human_reviewer,
        security_contact=security_contact,
        permitted_task_classes=permitted_task_classes,
        plan_review_mode=plan_review_mode,
        plan_authoriser=str(plan_authoriser).strip() if plan_authoriser else None,
        plan_authorisation_evidence=(str(plan_authorisation_evidence).strip() if plan_authorisation_evidence else None),
        pre_authorised_categories=pre_authorised_categories,
        existing_repo_mode=existing_repo_mode,
        confirm_overwrite_existing=(str(confirm_overwrite_existing).strip() if confirm_overwrite_existing else None),
        dry_run=bool(args.dry_run),
        output=args.output,
    )


def replace_line_prefix(text: str, prefix: str, replacement: str) -> str:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.startswith(prefix):
            lines[index] = replacement
            return "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    return text


def render_file_content(rel: str, text: str, cfg: InitConfig) -> str:

    if rel == "docs/project-context.md":
        text = replace_line_prefix(text, "- Service and purpose:", f"- Service and purpose: {cfg.project_name}")
        tracker_detail = "configure board URL"
        if cfg.tracker == "tickets":
            tracker_detail = "tickets/ folder in repository"
        text = replace_line_prefix(
            text,
            "- Authoritative tracker (Jira, GitHub Issues, or local tickets) and URL/path:",
            f"- Authoritative tracker (Jira, GitHub Issues, or local tickets) and URL/path: {cfg.tracker} | {tracker_detail}",
        )
        text = replace_line_prefix(
            text,
            "- Source code host (GitHub or GitLab) and URL:",
            f"- Source code host (GitHub or GitLab) and URL: {cfg.code_host} | {cfg.repository_url}",
        )
        text = replace_line_prefix(text, "- Protected base branch:", f"- Protected base branch: {cfg.protected_branch}")
        text = replace_line_prefix(
            text,
            "- Data classification and approved model/tools:",
            f"- Data classification and approved model/tools: {cfg.data_classification}; {cfg.approved_tool_model}",
        )
        text = replace_line_prefix(
            text,
            "- Build/test/lint/security commands:",
            (
                "- Build/test/lint/security commands: "
                f"build={cfg.build_command}; test={cfg.test_command}; lint={cfg.lint_command}; security={cfg.security_command}"
            ),
        )
        text = replace_line_prefix(
            text,
            "- Architecture and design references:",
            "- Architecture and design references: configure local architecture references",
        )
        text = replace_line_prefix(
            text,
            "- Plan folder:",
            f"- Plan folder: `{cfg.plan_path}`",
        )
        text = replace_line_prefix(
            text,
            "- Design folder:",
            f"- Design folder: `{cfg.design_path}`",
        )
        text = replace_line_prefix(
            text,
            "- Definition of Ready and human Product/BA approver:",
            f"- Definition of Ready and human Product/BA approver: {cfg.human_ready_approver}",
        )
        text = replace_line_prefix(
            text,
            "- Human engineering/PR reviewer:",
            f"- Human engineering/PR reviewer: {cfg.human_reviewer}",
        )
        text = replace_line_prefix(
            text,
            "- Escalation and security contact:",
            f"- Escalation and security contact: {cfg.security_contact}",
        )
        text = replace_line_prefix(
            text,
            "- Explicitly prohibited operations:",
            "- Explicitly prohibited operations: self-approval, self-merge, unauthorised scope changes, credential creation",
        )

    if rel == "docs/implementation-planning-policy.md":
        if cfg.plan_review_mode == "pre_authorised_execution":
            auth_line = (
                "- Human authoriser, date and evidence: "
                f"{cfg.plan_authoriser}; evidence={cfg.plan_authorisation_evidence}"
            )
            categories = ", ".join(cfg.pre_authorised_categories)
        else:
            auth_line = "- Human authoriser, date and evidence: not pre-authorised; default human review required"
            categories = "none"
        text = replace_line_prefix(text, "- Human authoriser, date and evidence:", auth_line)
        text = replace_line_prefix(text, "- Pre-authorised categories:", f"- Pre-authorised categories: {categories}")

    if rel == "docs/agent-governance/workflow-map.yaml":
        text = replace_line_prefix(text, "source_of_truth:", f'source_of_truth: "{cfg.tracker}"')

    return text


@dataclass
class Action:
    source: Path
    destination: Path
    rel: str
    decision: str


def build_payload(source: Path, rel: str, cfg: InitConfig) -> bytes:
    raw = source.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw
    rendered = render_file_content(rel, text, cfg)
    return rendered.encode("utf-8")


def collect_actions(cfg: InitConfig) -> Tuple[List[Action], List[str], List[str]]:
    actions: List[Action] = []
    conflicts: List[str] = []

    for source in sorted(TEMPLATE_DIR.rglob("*")):
        if source.is_file():
            rel = source.relative_to(TEMPLATE_DIR)
            destination = cfg.target_dir / rel
            rel_text = rel.as_posix()

            if not destination.exists():
                actions.append(Action(source=source, destination=destination, rel=rel_text, decision="create"))
                continue

            payload = build_payload(source, rel_text, cfg)
            try:
                existing = destination.read_bytes()
            except OSError:
                existing = b""

            if payload == existing:
                actions.append(Action(source=source, destination=destination, rel=rel_text, decision="skip_unchanged"))
                continue

            if cfg.existing_repo_mode == "overwrite":
                actions.append(Action(source=source, destination=destination, rel=rel_text, decision="overwrite"))
            else:
                actions.append(Action(source=source, destination=destination, rel=rel_text, decision="skip_conflict"))
                conflicts.append(rel_text)

    manual_approvals = [
        "Confirm platform-enforced human-only Ready for Delivery approval transition.",
        "Confirm platform-enforced human review and merge gates.",
        "Configure approved agent identity and least privilege connector permissions.",
        "Configure secret handling outside repository files.",
        "Map logical workflow labels to real tracker transitions and IDs.",
        "Run onboarding smoke test and record human sign-off.",
    ]
    return actions, manual_approvals, conflicts


def apply_actions(cfg: InitConfig, actions: List[Action]) -> None:
    cfg.target_dir.mkdir(parents=True, exist_ok=True)
    for action in actions:
        if action.decision not in {"create", "overwrite"}:
            continue
        action.destination.parent.mkdir(parents=True, exist_ok=True)
        payload = build_payload(action.source, action.rel, cfg)
        with action.destination.open("wb") as handle:
            handle.write(payload)

    if cfg.tracker == "tickets":
        tickets_dir = cfg.target_dir / "tickets"
        tickets_dir.mkdir(parents=True, exist_ok=True)
        readme = tickets_dir / "README.md"
        if not readme.exists():
            readme.write_text(
                "# Local ticket tracker\n\n"
                "Use this folder when Jira or GitHub Issues is not configured.\n"
                "Create one markdown file per ticket and preserve human approval evidence,\n"
                "design/plan links, status transitions, and completion notes.\n",
                encoding="utf-8",
            )


def summarize_actions(actions: List[Action]) -> Dict[str, int]:
    counts = {
        "create": 0,
        "overwrite": 0,
        "skip_conflict": 0,
        "skip_unchanged": 0,
    }
    for action in actions:
        if action.decision in counts:
            counts[action.decision] += 1
    return counts


def emit_summary(cfg: InitConfig, actions: List[Action], conflicts: List[str], manual_approvals: List[str]) -> int:
    counts = summarize_actions(actions)
    nonempty_target = target_has_contents(cfg.target_dir)
    summary = {
        "status": "DRY_RUN" if cfg.dry_run else "CREATED",
        "target_dir": str(cfg.target_dir),
        "target_was_nonempty": nonempty_target,
        "existing_repo_mode": cfg.existing_repo_mode,
        "project_name": cfg.project_name,
        "tracker": cfg.tracker,
        "code_host": cfg.code_host,
        "repository_url": cfg.repository_url,
        "protected_branch": cfg.protected_branch,
        "plan_review_mode": cfg.plan_review_mode,
        "permitted_task_classes": cfg.permitted_task_classes,
        "planned_changes": counts,
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
        "outstanding_manual_approvals": manual_approvals,
    }
    if cfg.tracker == "tickets":
        summary["local_ticket_path"] = "tickets/"

    if cfg.output == "json":
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0

    print(f"Status: {summary['status']}")
    print(f"Target directory: {summary['target_dir']}")
    print(f"Project: {summary['project_name']}")
    print(f"Tracker: {summary['tracker']}")
    if cfg.tracker == "tickets":
        print("Local ticket path: tickets/")
    print(f"Code host: {summary['code_host']}")
    print(f"Protected branch: {summary['protected_branch']}")
    print(f"Plan review mode: {summary['plan_review_mode']}")
    print(f"Existing repository mode: {summary['existing_repo_mode']}")
    print("Planned file operations:")
    print(f"- create: {counts['create']}")
    print(f"- overwrite: {counts['overwrite']}")
    print(f"- skip_conflict: {counts['skip_conflict']}")
    print(f"- skip_unchanged: {counts['skip_unchanged']}")
    print(f"Conflict count: {len(conflicts)}")
    if conflicts:
        print("Conflicts (existing files were preserved):")
        for rel in conflicts:
            print(f"- {rel}")
    print("Outstanding manual approvals:")
    for item in manual_approvals:
        print(f"- {item}")
    return 0


def main() -> int:
    args = parse_args()
    try:
        cfg_data = load_config(args.config)
        cfg = build_config(args, cfg_data)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 2

    actions, manual_approvals, conflicts = collect_actions(cfg)
    if cfg.dry_run:
        return emit_summary(cfg, actions, conflicts, manual_approvals)

    try:
        apply_actions(cfg, actions)
    except OSError as exc:
        print(f"ERROR: failed to initialize project: {exc}")
        return 1

    return emit_summary(cfg, actions, conflicts, manual_approvals)


if __name__ == "__main__":
    sys.exit(main())
