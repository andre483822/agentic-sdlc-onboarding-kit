#!/usr/bin/env python3
"""Read-only project readiness checker.

Checks local configuration and distinguishes manual verification requirements.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

PASS = "PASS"
FAIL = "FAIL"
MANUAL = "MANUAL_VERIFICATION"

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_NAME = "check_project.py"
SCRIPT_PURPOSE = "Check that an installed project is ready for agent-driven delivery"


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

    def banner(self, project_dir: Path) -> None:
        rule = "=" * 68
        self.line(rule)
        self.line(f" Agentic SDLC Starter Kit {kit_version()} | {SCRIPT_NAME}")
        self.line(f" {SCRIPT_PURPOSE}")
        self.line(f" Project: {project_dir}")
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
class CheckResult:
    check_id: str
    status: str
    message: str
    path: str | None = None
    remediation: str | None = None

    def as_dict(self) -> Dict[str, str | None]:
        return {
            "check_id": self.check_id,
            "status": self.status,
            "message": self.message,
            "path": self.path,
            "remediation": self.remediation,
        }


def parse_args() -> argparse.Namespace:
    parser = FriendlyArgumentParser(description="Read-only project readiness report")
    parser.add_argument("--project-dir", default=".", help="Path to generated or existing project")
    parser.add_argument("--output", choices=["text", "json"], default="text")
    parser.add_argument("--verbose", action="store_true", help="Text output: also list every passing check")
    return parser.parse_args()


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def check_required_files(root: Path, results: List[CheckResult]) -> None:
    required = [
        "AGENTS.md",
        "docs/project-context.md",
        "docs/implementation-planning-policy.md",
        "docs/agent-governance/workflow-map.yaml",
        "docs/templates/task-metrics.json",
        "scripts/validate_metrics.py",
    ]
    for rel in required:
        path = root / rel
        if path.is_file():
            results.append(CheckResult(f"required_file:{rel}", PASS, "required file present", rel))
        else:
            results.append(
                CheckResult(
                    f"required_file:{rel}",
                    FAIL,
                    "required file missing",
                    rel,
                    "restore the file from the starter kit and re-run checks",
                )
            )


def check_review_templates(root: Path, results: List[CheckResult]) -> None:
    github_template = root / ".github/pull_request_template.md"
    gitlab_template = root / ".gitlab/merge_request_templates/Agent_Delivery.md"
    if github_template.is_file() or gitlab_template.is_file():
        results.append(
            CheckResult(
                "review_template_presence",
                PASS,
                "at least one review template is present",
                ".github/pull_request_template.md or .gitlab/merge_request_templates/Agent_Delivery.md",
            )
        )
        return
    results.append(
        CheckResult(
            "review_template_presence",
            FAIL,
            "no PR/MR template found",
            ".github/pull_request_template.md or .gitlab/merge_request_templates/Agent_Delivery.md",
            "add at least one review template that includes governance evidence fields",
        )
    )


def check_json(path: Path, check_id: str, results: List[CheckResult]) -> None:
    if not path.is_file():
        return
    try:
        json.loads(read_text(path))
    except (OSError, ValueError) as exc:
        results.append(
            CheckResult(
                check_id,
                FAIL,
                f"invalid JSON: {exc}",
                str(path),
                "fix JSON syntax and ensure UTF-8 encoded content",
            )
        )
        return
    results.append(CheckResult(check_id, PASS, "valid JSON", str(path)))


def extract_context_value(text: str, prefix: str) -> str:
    for line in text.splitlines():
        if line.startswith(prefix):
            _, _, tail = line.partition(":")
            return tail.strip()
    return ""


def check_project_context(root: Path, results: List[CheckResult]) -> None:
    path = root / "docs/project-context.md"
    if not path.is_file():
        return

    text = read_text(path)

    fields = [
        "- Service and purpose:",
        "- Authoritative tracker (Jira, GitHub Issues, or local tickets) and URL/path:",
        "- Source code host (GitHub or GitLab) and URL:",
        "- Protected base branch:",
        "- Data classification and approved model/tools:",
        "- Build/test/lint/security commands:",
        "- Definition of Ready and human Product/BA approver:",
        "- Human engineering/PR reviewer:",
        "- Escalation and security contact:",
        "- Explicitly prohibited operations:",
    ]
    for prefix in fields:
        value = extract_context_value(text, prefix)
        cid = f"project_context:{prefix.split(':')[0][2:].lower().replace(' ', '_')}"
        if not value or "TODO" in value:
            results.append(
                CheckResult(
                    cid,
                    FAIL,
                    "required project context field is missing or unresolved",
                    "docs/project-context.md",
                    f"set a concrete value for '{prefix}'",
                )
            )
        else:
            results.append(CheckResult(cid, PASS, "required project context field populated", "docs/project-context.md"))

    tracker_value = extract_context_value(text, "- Authoritative tracker (Jira, GitHub Issues, or local tickets) and URL/path:")
    tracker_lower = tracker_value.lower()
    if "tickets" in tracker_lower:
        tickets_dir = root / "tickets"
        if tickets_dir.is_dir():
            results.append(
                CheckResult(
                    "project_context:local_tickets_folder",
                    PASS,
                    "local tickets folder exists for tickets tracker mode",
                    "tickets/",
                )
            )
        else:
            results.append(
                CheckResult(
                    "project_context:local_tickets_folder",
                    FAIL,
                    "tickets tracker selected but tickets folder is missing",
                    "tickets/",
                    "create tickets/ and maintain one file per tracked task",
                )
            )

    command_value = extract_context_value(text, "- Build/test/lint/security commands:")
    if command_value and "=" in command_value and "TODO" not in command_value:
        results.append(
            CheckResult(
                "project_context:commands_format",
                PASS,
                "commands appear populated",
                "docs/project-context.md",
            )
        )
    else:
        results.append(
            CheckResult(
                "project_context:commands_format",
                FAIL,
                "build/test/lint/security command line is missing or malformed",
                "docs/project-context.md",
                "provide explicit command values in key=value format",
            )
        )

    plan_raw = extract_context_value(text, "- Plan folder:")
    design_raw = extract_context_value(text, "- Design folder:")

    def unwrap_ticks(value: str) -> str:
        return value.replace("`", "").strip()

    for label, raw in (("plan", plan_raw), ("design", design_raw)):
        folder = unwrap_ticks(raw)
        check_id = f"project_context:{label}_folder_exists"
        if not folder:
            results.append(
                CheckResult(
                    check_id,
                    FAIL,
                    f"{label} folder path is missing",
                    "docs/project-context.md",
                    f"set {label} folder path to a valid relative directory",
                )
            )
            continue
        candidate = root / folder
        if candidate.is_dir():
            results.append(CheckResult(check_id, PASS, f"{label} folder exists", folder))
        else:
            results.append(
                CheckResult(
                    check_id,
                    FAIL,
                    f"{label} folder path does not exist",
                    folder,
                    f"create directory '{folder}' or update docs/project-context.md",
                )
            )


def check_planning_policy(root: Path, results: List[CheckResult]) -> None:
    path = root / "docs/implementation-planning-policy.md"
    if not path.is_file():
        return
    text = read_text(path)

    if "Default mode: `human_review_required`" in text:
        results.append(CheckResult("planning_policy:default_mode", PASS, "default mode is human review", str(path)))
    else:
        results.append(
            CheckResult(
                "planning_policy:default_mode",
                FAIL,
                "default human review mode missing",
                str(path),
                "set default mode to human_review_required",
            )
        )

    if re.search(r"Human authoriser, date and evidence:\s*TODO", text):
        results.append(
            CheckResult(
                "planning_policy:authoriser_evidence",
                FAIL,
                "human authoriser/evidence is unresolved",
                str(path),
                "set named human evidence or explicitly state no pre-authorisation",
            )
        )
    else:
        results.append(
            CheckResult(
                "planning_policy:authoriser_evidence",
                PASS,
                "human authoriser/evidence line is resolved",
                str(path),
            )
        )


def check_workflow(root: Path, results: List[CheckResult]) -> None:
    path = root / "docs/agent-governance/workflow-map.yaml"
    if not path.is_file():
        return
    text = read_text(path)

    source = ""
    for line in text.splitlines():
        if line.strip().startswith("source_of_truth:"):
            source = line.split(":", 1)[1].strip().strip('"')
            break

    if source in {"jira", "github", "tickets"}:
        results.append(CheckResult("workflow_map:source_of_truth", PASS, "source_of_truth configured", str(path)))
    else:
        results.append(
            CheckResult(
                "workflow_map:source_of_truth",
                FAIL,
                "source_of_truth is unresolved or invalid",
                str(path),
                "set source_of_truth to jira, github, or tickets",
            )
        )


def append_manual_checks(results: List[CheckResult]) -> None:
    manual_checks = [
        (
            "manual:tracker_transitions",
            "verify real tracker transition IDs and ensure human-only Ready for Delivery approval is enforced",
        ),
        (
            "manual:identity_and_permissions",
            "verify auditable managed identity and least-privilege connector permissions",
        ),
        (
            "manual:model_approval",
            "verify model/tool approvals and information boundary approvals in service governance",
        ),
        (
            "manual:branch_protection",
            "verify real branch protection and required review checks on platform",
        ),
        (
            "manual:secrets_and_data",
            "verify secret management and data classification controls outside repository files",
        ),
    ]
    for check_id, message in manual_checks:
        results.append(CheckResult(check_id, MANUAL, message))


def compute_summary(results: List[CheckResult]) -> Dict[str, object]:
    fail_count = sum(1 for result in results if result.status == FAIL)
    pass_count = sum(1 for result in results if result.status == PASS)
    manual_count = sum(1 for result in results if result.status == MANUAL)

    overall = FAIL if fail_count else PASS
    return {
        "overall_status": overall,
        "pass_count": pass_count,
        "fail_count": fail_count,
        "manual_verification_count": manual_count,
        "manual_verification_required": manual_count > 0,
    }


GROUP_LABELS = {
    "required_file": "Required file",
    "review_template_presence": "Review template",
    "project_context": "Project context",
    "planning_policy": "Planning policy",
    "workflow_map": "Workflow map",
    "json": "JSON file",
    "governance": "Governance rules",
    "manual": "Manual check",
}


RULE_LABELS = {
    "gates.required_markers": "AGENTS.md gate rules",
    "role.developer_gates": "developer role gate rules",
    "planning.required_constraints": "implementation planning policy",
    "copilot.required_constraints": "copilot instructions",
    "template.pr_required_fields": "pull request template fields",
    "template.mr_required_fields": "merge request template fields",
    "comments.required_markers": "ticket comment templates",
    "workflow.human_only_gates": "workflow map human-only transitions",
    "workflow.agent_scope_violation": "workflow map agent permissions",
    "workflow.preconditions": "workflow map preconditions",
    "references.existing_path": "referenced file exists",
}


def friendly_name(check_id: str) -> str:
    """Readable label for a machine check id; the id itself is unchanged in JSON output."""
    group, _, detail = check_id.partition(":")
    if group == "governance" and detail in RULE_LABELS:
        return f"Governance rules: {RULE_LABELS[detail]}"
    label = GROUP_LABELS.get(group, group.replace("_", " ").capitalize())
    detail = detail.replace("_", " ")
    return f"{label}: {detail}" if detail else label


def relativize_paths(root: Path, results: List[CheckResult]) -> None:
    for result in results:
        if result.path and Path(result.path).is_absolute():
            try:
                result.path = Path(result.path).resolve().relative_to(root).as_posix()
            except ValueError:
                pass


def check_governance_language(root: Path, results: List[CheckResult]) -> None:
    """Reuse the instruction validator so both tools agree on gate language in AGENTS.md and templates."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import validate_instructions
        findings = validate_instructions.validate(root, strict_placeholders=False)
    except Exception as exc:  # noqa: BLE001 - never let the optional cross-check crash the readiness report
        results.append(
            CheckResult(
                "manual:governance_rules",
                MANUAL,
                f"could not run the governance rules check ({exc}); run validate_instructions.py yourself",
            )
        )
        return
    errors = [
        f for f in findings
        if f.severity == validate_instructions.ERROR and not f.rule_id.endswith(".missing_file")
    ]
    if not errors:
        results.append(
            CheckResult(
                "governance:gate_language",
                PASS,
                "AGENTS.md, templates and workflow map contain the kit's gate rules",
            )
        )
    for finding in errors:
        results.append(
            CheckResult(
                f"governance:{finding.rule_id}",
                FAIL,
                finding.message,
                finding.path,
                finding.remediation,
            )
        )


def print_text(
    summary: Dict[str, object], results: List[CheckResult], verbose: bool, project_dir: Path, log: Log
) -> None:
    failed = [r for r in results if r.status == FAIL]
    manual = [r for r in results if r.status == MANUAL]
    passed = [r for r in results if r.status == PASS]

    log.line()
    if failed:
        print(f"FAILED CHECKS ({len(failed)}) - fix these first")
        for result in failed:
            where = f" [{result.path}]" if result.path else ""
            print(f"  x {friendly_name(result.check_id)}{where}")
            print(f"      problem: {result.message}")
            if result.remediation:
                print(f"      fix: {result.remediation}")
        print()
    if manual:
        print(f"MANUAL VERIFICATION ({len(manual)}) - confirm these on your platform; this script cannot see them")
        for result in manual:
            print(f"  ? {result.message}")
        print()
    print(f"PASSED CHECKS: {len(passed)}" + ("" if verbose else "  (add --verbose to list them)"))
    if verbose:
        for result in passed:
            where = f" [{result.path}]" if result.path else ""
            print(f"  ok {friendly_name(result.check_id)}{where}")
    print()
    print(f"Overall status: {summary['overall_status']}")
    print(
        "Counts: "
        f"PASS={summary['pass_count']} "
        f"FAIL={summary['fail_count']} "
        f"MANUAL_VERIFICATION={summary['manual_verification_count']}"
    )
    if failed:
        print(f"RESULT: FAIL - {len(failed)} check(s) failed. Fix the items above, then run this check again.")
    else:
        print(
            f"RESULT: PASS - local files are ready. {len(manual)} manual verification(s) remain; "
            "PASS does not cover platform settings."
        )
        print("Next steps:")
        print("  1. Confirm the manual verifications above on your platform.")
        print("  2. Run the onboarding smoke test: docs/onboarding/04-smoke-test.md.")
        print("  (This report already includes the governance-rule checks of validate_instructions.py.)")


def main() -> int:
    args = parse_args()
    log = Log(enabled=args.output == "text")
    root = Path(args.project_dir).resolve()
    log.banner(root)
    if not root.is_dir():
        print(f"ERROR: project directory does not exist or is not a directory: {root}")
        log.line()
        log.line("RESULT: FAIL - nothing was checked. Pass the folder of the installed project with --project-dir.")
        return 2

    results: List[CheckResult] = []
    steps = [
        ("Checking required files and review templates", [
            lambda: check_required_files(root, results),
            lambda: check_review_templates(root, results),
        ]),
        ("Checking project context", [lambda: check_project_context(root, results)]),
        ("Checking planning policy and workflow map", [
            lambda: check_planning_policy(root, results),
            lambda: check_workflow(root, results),
        ]),
        ("Checking JSON files", [
            lambda: check_json(root / "docs/templates/task-metrics.json", "json:task_metrics_template", results),
            lambda: check_json(root / "docs/examples/DEMO-123-metrics.json", "json:metrics_example", results),
        ]),
        ("Checking governance rules in AGENTS.md and templates", [
            lambda: check_governance_language(root, results),
        ]),
    ]
    for number, (title, checks) in enumerate(steps, start=1):
        log.step(number, len(steps), f"{title} ...")
        before = len(results)
        for run_check in checks:
            run_check()
        added = results[before:]
        failed_here = sum(1 for r in added if r.status == FAIL)
        log.line(f"      {len(added)} check(s), {failed_here} failed")

    append_manual_checks(results)
    relativize_paths(root, results)
    summary = compute_summary(results)

    payload = {
        "summary": summary,
        "results": [result.as_dict() for result in results],
    }

    if args.output == "json":
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print_text(summary, results, args.verbose, root, log)

    return 1 if summary["overall_status"] == FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
