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

SCRIPT_NAME = "init_project.py"
SCRIPT_PURPOSE = "Install the Agentic SDLC starter kit into a target repository"


def kit_version() -> str:
    """Kit version from the VERSION file shipped next to scripts/, or 'dev' when absent."""
    try:
        return (ROOT / "VERSION").read_text(encoding="utf-8").strip() or "dev"
    except OSError:
        return "dev"


class Log:
    """Progress output for people. Silent in JSON mode so stdout stays valid JSON."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def line(self, message: str = "") -> None:
        if self.enabled:
            print(message, flush=True)

    def banner(self, mode_text: str) -> None:
        rule = "=" * 68
        self.line(rule)
        self.line(f" Agentic SDLC Starter Kit {kit_version()} | {SCRIPT_NAME}")
        self.line(f" {SCRIPT_PURPOSE}")
        self.line(f" Mode: {mode_text}")
        self.line(rule)

    def step(self, number: int, total: int, message: str) -> None:
        self.line(f"[{number}/{total}] {message}")


class FriendlyArgumentParser(argparse.ArgumentParser):
    """Report argument mistakes in one clear line instead of dumping the full usage text."""

    def error(self, message: str) -> None:
        sys.stderr.write(
            f"ERROR: {message}\n"
            f"Run 'python scripts/{SCRIPT_NAME} --help' to see every option and its valid values.\n"
        )
        raise SystemExit(2)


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
    parser = FriendlyArgumentParser(
        description="Initialize a project from template/ safely",
        epilog="Required values may be supplied on the command line, in --config, or via --interactive. "
        "Command-line values take precedence over config values.",
    )
    parser.add_argument("--target-dir", help="Required: target directory, outside the kit directory; its parent must exist")
    parser.add_argument("--config", help="Path to a JSON object of option values (use underscores for hyphens)")
    parser.add_argument("--interactive", action="store_true", help="Prompt for missing fields")

    parser.add_argument("--project-name", help="Required: non-empty project name")
    parser.add_argument("--tracker", choices=sorted(ALLOWED_TRACKERS), help="Required: authoritative work tracker")
    parser.add_argument("--code-host", choices=sorted(ALLOWED_CODE_HOSTS), help="Required: source code host")
    parser.add_argument("--repository-url", help="Required: http(s) or ssh URL, or git@host:path")
    parser.add_argument("--protected-branch", help="Required: protected base branch name, e.g. main")
    parser.add_argument("--approved-tool-model", help="Required: your organisation's approved tool/model")
    parser.add_argument("--data-classification", help="Required: your organisation's data classification")
    parser.add_argument("--build-command", help="Required: project build command")
    parser.add_argument("--test-command", help="Required: project test command")
    parser.add_argument("--lint-command", help="Project lint command (default: not_configured)")
    parser.add_argument("--security-command", help="Project security command (default: not_configured)")
    parser.add_argument("--plan-path", help="Plan folder path (default: docs/plans/)")
    parser.add_argument("--design-path", help="Design folder path (default: docs/designs/)")
    parser.add_argument("--human-ready-approver", help="Required: human Product/BA readiness approver")
    parser.add_argument("--human-reviewer", help="Required: human engineering reviewer")
    parser.add_argument("--security-contact", help="Required: security escalation contact")
    parser.add_argument("--permitted-task-classes", help="Required: comma-separated, organisation-approved task classes")
    parser.add_argument("--plan-review-mode", choices=sorted(PLAN_MODES), help="Plan review mode (default: human_review_required)")
    parser.add_argument("--plan-authoriser", help="Named human authoriser for pre_authorised_execution")
    parser.add_argument("--plan-authorisation-evidence", help="Approval evidence for pre_authorised_execution")
    parser.add_argument("--pre-authorised-categories", help="Comma-separated approved categories for pre_authorised_execution")
    parser.add_argument(
        "--existing-repo-mode",
        choices=sorted(EXISTING_REPO_MODES),
        help="When target directory is non-empty: merge (default, safe) or overwrite (destructive)",
    )
    parser.add_argument(
        "--confirm-overwrite-existing",
        help=(
            "Required when using --existing-repo-mode overwrite. "
            f"Must be exactly: {OVERWRITE_CONFIRM_TOKEN}"
        ),
    )

    parser.add_argument("--dry-run", action="store_true", help="Preview actions without writing files")
    parser.add_argument("--output", choices=["text", "json"], default="text", help="Summary format (default: text)")
    return parser.parse_args()


def load_config(path: str | None) -> Dict[str, object]:
    if not path:
        return {}
    config_path = Path(path).resolve()
    try:
        # utf-8-sig accepts files saved with or without a BOM (PowerShell 5.1 and Notepad add one).
        raw = config_path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as exc:
        raise ValueError(f"config file not found: {config_path}. Check the path given to --config.") from exc
    except OSError as exc:
        raise ValueError(f"cannot read config file {config_path}: {exc}") from exc
    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise ValueError(f"invalid JSON config: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("config must be a JSON object")
    valid_keys = set(InitConfig.__dataclass_fields__) - {"dry_run", "output"}
    seen: set[str] = set()
    for key, value in data.items():
        field = key.replace("-", "_")
        if field not in valid_keys:
            raise ValueError(f"unknown config key: {key}. Use --help for supported options; "
                             "output and dry-run are command-line only")
        if field in seen:
            raise ValueError(f"duplicate config option: {field} (use either underscores or hyphens)")
        if value is None:
            raise ValueError(f"config value for {key} cannot be null; omit it or provide a value")
        seen.add(field)
    return data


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
        host, path = value[4:].split(":", 1)
        return bool(host and path and not any(c.isspace() for c in value))
    try:
        parsed = urlparse(value)
        hostname = parsed.hostname
        parsed.port
    except ValueError:
        return False
    if any(c.isspace() for c in value):
        return False
    if parsed.scheme in {"http", "https", "ssh"} and hostname:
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
    if not value or not value.strip():
        errors.append(
            f"missing required input: {name} "
            f"(provide a non-empty --{name.replace('_', '-')} or set \"{name}\" in the --config file)"
        )
        return ""
    return value.strip()


def build_config(args: argparse.Namespace, cfg: Dict[str, object]) -> InitConfig:
    interactive = bool(args.interactive)
    errors: List[str] = []

    def selected_value(field: str) -> object:
        value = getattr(args, field)
        if value is not None:
            return value
        return cfg.get(field, cfg.get(field.replace("_", "-")))

    def get_text(field: str, prompt_text: str, default: str | None = None, required: bool = False) -> str:
        selected = selected_value(field)
        if selected is None:
            selected = default
        if interactive:
            if required and (selected is None or selected == ""):
                selected = prompt_if_needed(selected, prompt_text)
        if selected is None:
            return require_str(field, "", errors) if required else ""
        if not isinstance(selected, str):
            errors.append(f"{field} must be a non-empty string")
            return ""
        return require_str(field, selected, errors)

    def get_list(field: str) -> List[str]:
        value = selected_value(field)
        if value is None:
            return []
        if not isinstance(value, (str, list)) or (
            isinstance(value, list) and any(not isinstance(item, str) or not item.strip() for item in value)
        ):
            errors.append(f"{field} must be a comma-separated string or JSON array of non-empty strings")
            return []
        return split_csv(value)

    target_str = get_text("target_dir", "target directory", required=True)
    project_name = get_text("project_name", "project name", required=True)
    tracker = get_text("tracker", "tracker (jira|github|tickets)", required=True).lower()
    code_host = get_text("code_host", "code host (github|gitlab)", required=True).lower()
    repository_url = get_text("repository_url", "repository URL", required=True)
    protected_branch = get_text("protected_branch", "protected base branch", required=True)
    approved_tool_model = get_text("approved_tool_model", "approved tool/model", required=True)
    data_classification = get_text("data_classification", "data classification", required=True)
    build_command = get_text("build_command", "build command", required=True)
    test_command = get_text("test_command", "test command", required=True)
    human_ready_approver = get_text("human_ready_approver", "human Product/BA readiness approver", required=True)
    human_reviewer = get_text("human_reviewer", "human engineering reviewer", required=True)
    security_contact = get_text("security_contact", "security contact", required=True)

    lint_command = get_text("lint_command", "lint command", default="not_configured")
    security_command = get_text("security_command", "security command", default="not_configured")
    plan_path = get_text("plan_path", "plan path", default="docs/plans/")
    design_path = get_text("design_path", "design path", default="docs/designs/")

    permitted_task_classes = get_list("permitted_task_classes")
    if not permitted_task_classes and interactive:
        permitted_task_classes = split_csv(prompt_if_needed(None, "permitted task classes (comma-separated)"))
    if not permitted_task_classes:
        errors.append("missing required input: permitted_task_classes (provide comma-separated task classes)")

    plan_review_mode = get_text("plan_review_mode", "plan review mode", default="human_review_required")
    plan_authoriser = get_text("plan_authoriser", "plan authoriser")
    plan_authorisation_evidence = get_text("plan_authorisation_evidence", "plan authorisation evidence")
    pre_authorised_categories = get_list("pre_authorised_categories")
    existing_repo_mode = get_text("existing_repo_mode", "existing repository mode", default="merge")
    confirm_overwrite_existing = get_text("confirm_overwrite_existing", "overwrite confirmation")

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
        errors.append("repository_url must be an http(s) or ssh URL, or git@host:path (e.g. https://github.com/org/repo)")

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
            existing = destination.read_bytes()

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


def emit_summary(
    cfg: InitConfig,
    actions: List[Action],
    conflicts: List[str],
    manual_approvals: List[str],
    target_was_nonempty: bool,
    log: Log,
) -> int:
    counts = summarize_actions(actions)
    overwritten = [action.rel for action in actions if action.decision == "overwrite"]
    summary = {
        "status": "DRY_RUN" if cfg.dry_run else "CREATED",
        "target_dir": str(cfg.target_dir),
        "target_was_nonempty": target_was_nonempty,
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
        "overwritten": overwritten,
        "outstanding_manual_approvals": manual_approvals,
    }
    if cfg.tracker == "tickets":
        summary["local_ticket_path"] = "tickets/"

    if cfg.output == "json":
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0

    verb = "would be" if cfg.dry_run else "were"
    log.step(4, 4, "Summary")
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
    print(f"File operations ({'preview' if cfg.dry_run else 'done'}):")
    print(f"- create: {counts['create']}")
    print(f"- overwrite: {counts['overwrite']}")
    print(f"- skip_conflict: {counts['skip_conflict']} (existing file kept)")
    print(f"- skip_unchanged: {counts['skip_unchanged']} (already identical)")
    if overwritten:
        print(f"Existing files that {verb} overwritten:")
        for rel in overwritten:
            print(f"- {rel}")
    if conflicts:
        print(f"Conflicts: {len(conflicts)} existing file(s) {verb} kept unchanged (merge mode):")
        for rel in conflicts:
            print(f"- {rel}")
        print(f"  The kit's version of each file is in {TEMPLATE_DIR}.")
        print("  Merge the kit content into these files by hand. AGENTS.md and the PR/MR template must")
        print("  keep the kit's gate rules, or validate_instructions.py will report errors.")
        print("  To replace them instead (needs human approval), see Use Case 3 in ADOPTION_KIT_GUIDE.md.")
    print("Outstanding manual approvals (cannot be done by this script):")
    for item in manual_approvals:
        print(f"- {item}")

    print()
    if cfg.dry_run:
        done = "dry run complete, no files were written"
    else:
        done = f"{counts['create'] + counts['overwrite']} file(s) written to {cfg.target_dir}"
    if conflicts:
        needed = "would need a manual merge" if cfg.dry_run else "must be merged by hand"
        todo = f"{len(conflicts)} conflicting file(s) {needed} (see Conflicts above)"
        print(f"RESULT: PASS WITH ACTION NEEDED - {done}; {todo}.")
    else:
        print(f"RESULT: PASS - {done}.")
    if cfg.dry_run:
        print("Next step: run the same command again without --dry-run to apply these changes.")
    else:
        print("Next steps (run from the kit folder):")
        print(f'  1. python scripts/check_project.py --project-dir "{cfg.target_dir}"')
        print(f'  2. python scripts/validate_instructions.py --project-dir "{cfg.target_dir}"')
        print("  3. Open docs/onboarding/01-prerequisites.md in the target repository and continue from there.")
    return 0


def main() -> int:
    args = parse_args()
    log = Log(enabled=args.output == "text")
    log.banner("DRY RUN (no files will be written)" if args.dry_run else "APPLY (files will be written)")

    log.step(1, 4, "Checking inputs ...")
    try:
        cfg_data = load_config(args.config)
        cfg = build_config(args, cfg_data)
    except ValueError as exc:
        for message in str(exc).splitlines():
            print(f"ERROR: {message}")
        log.line()
        log.line("RESULT: FAIL - inputs are invalid. Fix the errors above and run the command again.")
        log.line(f"Tip: python scripts/{SCRIPT_NAME} --help lists every option and its valid values.")
        return 2
    log.line(f"      OK: project '{cfg.project_name}', tracker {cfg.tracker}, code host {cfg.code_host}")

    if not TEMPLATE_DIR.is_dir():
        print(f"ERROR: template directory not found: {TEMPLATE_DIR}. Use a complete starter kit or source checkout.")
        log.line("RESULT: FAIL - the kit folder is incomplete. Download and extract the release ZIP again.")
        return 1
    log.step(2, 4, f"Scanning the kit template against {cfg.target_dir} ...")
    try:
        target_was_nonempty = target_has_contents(cfg.target_dir)
        actions, manual_approvals, conflicts = collect_actions(cfg)
    except OSError as exc:
        print(f"ERROR: failed to inspect project files: {exc}")
        log.line("RESULT: FAIL - could not read the target folder. Check that it exists and you can read it.")
        return 1
    if not actions:
        print(f"ERROR: no template files found in {TEMPLATE_DIR}. Use a complete starter kit or source checkout.")
        log.line("RESULT: FAIL - the kit template is empty. Download and extract the release ZIP again.")
        return 1
    counts = summarize_actions(actions)
    log.line(
        f"      {len(actions)} template files: {counts['create']} new, {counts['skip_unchanged']} identical, "
        f"{counts['overwrite']} to overwrite, {counts['skip_conflict']} conflicts"
    )

    if cfg.dry_run:
        log.step(3, 4, "Skipping writes (dry run)")
    else:
        log.step(3, 4, "Writing files ...")
        for action in actions:
            if action.decision in {"overwrite", "skip_conflict"}:
                label = "overwriting" if action.decision == "overwrite" else "kept existing"
                log.line(f"      {label}: {action.rel}")
        try:
            apply_actions(cfg, actions)
        except OSError as exc:
            print(f"ERROR: failed to initialize project: {exc}")
            log.line("RESULT: FAIL - writing stopped part-way. Review the target folder (git status) before retrying.")
            return 1
        log.line(f"      wrote {counts['create'] + counts['overwrite']} file(s)")

    return emit_summary(cfg, actions, conflicts, manual_approvals, target_was_nonempty, log)


if __name__ == "__main__":
    sys.exit(main())
