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
    parser = argparse.ArgumentParser(description="Read-only project readiness report")
    parser.add_argument("--project-dir", default=".", help="Path to generated or existing project")
    parser.add_argument("--output", choices=["text", "json"], default="text")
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


def print_text(summary: Dict[str, object], results: List[CheckResult]) -> None:
    print(f"Overall status: {summary['overall_status']}")
    print(
        "Counts: "
        f"PASS={summary['pass_count']} "
        f"FAIL={summary['fail_count']} "
        f"MANUAL_VERIFICATION={summary['manual_verification_count']}"
    )
    print("")
    for result in results:
        path_text = f" [{result.path}]" if result.path else ""
        print(f"{result.status} {result.check_id}{path_text}: {result.message}")
        if result.remediation:
            print(f"  remediation: {result.remediation}")


def main() -> int:
    args = parse_args()
    root = Path(args.project_dir).resolve()
    if not root.is_dir():
        print("ERROR: project directory does not exist or is not a directory")
        return 2

    results: List[CheckResult] = []
    check_required_files(root, results)
    check_review_templates(root, results)
    check_project_context(root, results)
    check_planning_policy(root, results)
    check_workflow(root, results)

    check_json(root / "docs/templates/task-metrics.json", "json:task_metrics_template", results)
    check_json(root / "docs/examples/DEMO-123-metrics.json", "json:metrics_example", results)

    append_manual_checks(results)
    summary = compute_summary(results)

    payload = {
        "summary": summary,
        "results": [result.as_dict() for result in results],
    }

    if args.output == "json":
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print_text(summary, results)

    return 1 if summary["overall_status"] == FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
