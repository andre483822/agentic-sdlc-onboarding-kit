#!/usr/bin/env python3
"""Deterministic cross-file instruction consistency validation."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Set

ERROR = "error"
WARNING = "warning"
ONBOARDING_WARNING_RULES = {"workflow.unresolved_source_of_truth", "placeholders.todo"}

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_NAME = "validate_instructions.py"
SCRIPT_PURPOSE = "Check that governance instructions are consistent across files"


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
        self.total_steps = 4
        self.steps_done = 0

    def line(self, message: str = "") -> None:
        if self.enabled:
            print(message, flush=True)

    def banner(self, project_dir: Path, strict: bool) -> None:
        rule = "=" * 68
        self.line(rule)
        self.line(f" Agentic SDLC Starter Kit {kit_version()} | {SCRIPT_NAME}")
        self.line(f" {SCRIPT_PURPOSE}")
        self.line(f" Project: {project_dir}")
        self.line(f" Placeholders: {'strict (TODO is an error)' if strict else 'lenient (TODO is a note)'}")
        self.line(rule)

    def progress(self, message: str) -> None:
        self.steps_done += 1
        self.line(f"[{self.steps_done}/{self.total_steps}] {message}")


class FriendlyArgumentParser(argparse.ArgumentParser):
    """Report argument mistakes in one clear line instead of dumping the full usage text."""

    def error(self, message: str) -> None:
        sys.stderr.write(
            f"ERROR: {message}\n"
            f"Run 'python scripts/{SCRIPT_NAME} --help' to see every option and its valid values.\n"
        )
        raise SystemExit(2)


@dataclass
class Finding:
    rule_id: str
    severity: str
    message: str
    path: str
    remediation: str

    def as_dict(self) -> Dict[str, str]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity,
            "message": self.message,
            "path": self.path,
            "remediation": self.remediation,
        }


def parse_args() -> argparse.Namespace:
    parser = FriendlyArgumentParser(description="Validate instruction consistency invariants")
    parser.add_argument("--project-dir", default="template", help="Project root to validate")
    parser.add_argument("--output", choices=["text", "json"], default="text")
    parser.add_argument(
        "--strict-placeholders",
        action="store_true",
        help="Treat unresolved TODO placeholders as errors instead of warnings",
    )
    return parser.parse_args()


def add_finding(
    findings: List[Finding],
    rule_id: str,
    severity: str,
    path: str,
    message: str,
    remediation: str,
) -> None:
    findings.append(Finding(rule_id, severity, message, path, remediation))


def read_required(path: Path, findings: List[Finding], rule_prefix: str) -> str:
    if not path.is_file():
        add_finding(
            findings,
            f"{rule_prefix}.missing_file",
            ERROR,
            str(path),
            "required file is missing",
            "restore this file and keep instruction sources aligned",
        )
        return ""
    return path.read_text(encoding="utf-8")


def check_contains(
    findings: List[Finding],
    text: str,
    expected: Iterable[str],
    path: str,
    rule_id: str,
    remediation: str,
) -> None:
    text_lower = text.lower()
    missing = [item for item in expected if item.lower() not in text_lower]
    if missing:
        add_finding(
            findings,
            rule_id,
            ERROR,
            path,
            "missing required policy markers: " + ", ".join(missing),
            f"add the missing wording to {path}: copy it from the kit's template/{path} "
            f"(a merge keeps your existing file, so the kit's wording is not in it). Then: {remediation}",
        )


def extract_paths_from_backticks(text: str) -> Set[str]:
    found = set()
    for token in re.findall(r"`([^`]+)`", text):
        candidate = token.strip()
        if not candidate:
            continue
        if candidate.startswith("http://") or candidate.startswith("https://"):
            continue
        if "<" in candidate or ">" in candidate:
            continue
        if "/" in candidate or candidate.endswith(".md") or candidate.endswith(".yaml") or candidate.endswith(".json"):
            found.add(candidate)
    return found


def check_referenced_files(project_root: Path, files: Dict[str, str], findings: List[Finding]) -> None:
    for rel_path, text in files.items():
        for candidate in sorted(extract_paths_from_backticks(text)):
            normalized = candidate.rstrip("/")
            target = project_root / normalized
            if target.exists():
                continue
            add_finding(
                findings,
                "references.existing_path",
                ERROR,
                rel_path,
                f"referenced file/path does not exist: {candidate}",
                "fix the reference path or add the referenced file",
            )


def section_items(yaml_text: str, section: str) -> List[str]:
    lines = yaml_text.splitlines()
    in_section = False
    items: List[str] = []
    for line in lines:
        if re.match(rf"^{re.escape(section)}:\s*$", line):
            in_section = True
            continue
        if in_section and re.match(r"^[^\s].*:\s*$", line):
            break
        if in_section:
            match = re.match(r'^\s*-\s*"?(.*?)"?\s*$', line)
            if match:
                value = match.group(1).strip()
                if value:
                    items.append(value)
    return items


def check_placeholders(
    findings: List[Finding],
    rel_path: str,
    text: str,
    strict: bool,
) -> None:
    if "TODO" not in text:
        return
    severity = ERROR if strict else WARNING
    add_finding(
        findings,
        "placeholders.todo",
        severity,
        rel_path,
        "unresolved TODO placeholder detected",
        "replace TODO placeholders with concrete values for operational use",
    )


def validate(project_root: Path, strict_placeholders: bool, progress=None) -> List[Finding]:
    findings: List[Finding] = []
    notify = progress or (lambda message: None)

    files: Dict[str, str] = {}
    required_paths = [
        "AGENTS.md",
        ".github/copilot-instructions.md",
        ".agents/roles/business-analyst.md",
        ".agents/roles/developer.md",
        ".agents/roles/reviewer.md",
        ".agents/roles/tester.md",
        "docs/implementation-planning-policy.md",
        "docs/agent-governance/workflow-map.yaml",
        ".github/pull_request_template.md",
        ".gitlab/merge_request_templates/Agent_Delivery.md",
        "docs/agent-metrics/SCHEMA.md",
        "docs/templates/task-metrics.json",
        "docs/templates/ticket-comments.md",
    ]

    notify(f"Reading {len(required_paths)} required instruction files ...")
    for rel in required_paths:
        rel_path = Path(rel)
        content = read_required(project_root / rel_path, findings, "required")
        files[rel] = content

    if any(finding.severity == ERROR and finding.rule_id.endswith("missing_file") for finding in findings):
        return findings

    notify("Checking policy wording in AGENTS.md, role prompts and templates ...")
    agents = files["AGENTS.md"]
    planning = files["docs/implementation-planning-policy.md"]
    workflow = files["docs/agent-governance/workflow-map.yaml"]
    copilot = files[".github/copilot-instructions.md"]
    developer = files[".agents/roles/developer.md"]
    pr_template = files[".github/pull_request_template.md"]
    mr_template = files[".gitlab/merge_request_templates/Agent_Delivery.md"]
    ticket_comments = files["docs/templates/ticket-comments.md"]

    check_contains(
        findings,
        agents,
        [
            "Ready for Delivery",
            "active isolated feature branch",
            "docs/designs/<TICKET-ID>-<slug>-design.md",
            "docs/plans/<TICKET-ID>-<slug>-plan.md",
            "human_review_required",
            "pre_authorised_execution",
            "never self-approve, merge, deploy or mark Done",
            "docs/agent-metrics/<TICKET-ID>.json",
        ],
        "AGENTS.md",
        "gates.required_markers",
        "restore mandatory gate language in AGENTS.md",
    )

    check_contains(
        findings,
        developer,
        [
            "Ready for Delivery ticket",
            "active isolated branch",
            "summary design",
            "high-level implementation plan",
            "stop for material deviation",
        ],
        ".agents/roles/developer.md",
        "role.developer_gates",
        "align developer role prompt with canonical gate sequence",
    )

    check_contains(
        findings,
        planning,
        [
            "Default mode: `human_review_required`",
            "Optional mode: `pre_authorised_execution`",
            "Neither mode waives human ticket readiness",
            "Material plan deviations always require a human decision",
        ],
        "docs/implementation-planning-policy.md",
        "planning.required_constraints",
        "restore planning policy fail-closed constraints",
    )

    check_contains(
        findings,
        copilot,
        [
            "authoritative policy",
            "human ticket readiness approval",
            "active branch",
            "task metrics",
            "human review/merge gates",
        ],
        ".github/copilot-instructions.md",
        "copilot.required_constraints",
        "ensure copilot instructions defer to AGENTS and repeat mandatory gates",
    )

    check_contains(
        findings,
        pr_template,
        [
            "Ready for Delivery human approval evidence",
            "Summary design",
            "Implementation plan",
            "Task metrics",
            "Human reviewer",
        ],
        ".github/pull_request_template.md",
        "template.pr_required_fields",
        "include governance evidence and metrics links in PR template",
    )

    check_contains(
        findings,
        mr_template,
        [
            "Ready for Delivery human approval evidence",
            "Summary design",
            "Implementation plan",
            "Task metrics",
            "Human reviewer",
        ],
        ".gitlab/merge_request_templates/Agent_Delivery.md",
        "template.mr_required_fields",
        "include governance evidence and metrics links in MR template",
    )

    check_contains(
        findings,
        ticket_comments,
        [
            "PLAN READY",
            "human_review_required",
            "pre_authorised_execution",
            "BLOCKED / PLAN DEVIATION",
            "Human decision required",
        ],
        "docs/templates/ticket-comments.md",
        "comments.required_markers",
        "preserve ticket comment templates for review and deviation controls",
    )

    notify("Checking file references and the workflow map ...")
    check_referenced_files(project_root, files, findings)

    human_only = section_items(workflow, "human_only")
    agent_if_authorised = section_items(workflow, "agent_if_authorised")
    preconditions = section_items(workflow, "preconditions_for_in_progress")

    required_human_rules = [
        "In Refinement -> Ready for Delivery",
        "Ready for Merge -> Merged",
        "Merged -> Done",
    ]
    for rule in required_human_rules:
        if not any(rule in item for item in human_only):
            add_finding(
                findings,
                "workflow.human_only_gates",
                ERROR,
                "docs/agent-governance/workflow-map.yaml",
                f"missing required human-only transition: {rule}",
                "add required human-only transitions in workflow map",
            )

    forbidden_agent_terms = ["Done", "Merged", "Ready for Merge"]
    for item in agent_if_authorised:
        if any(term in item for term in forbidden_agent_terms):
            add_finding(
                findings,
                "workflow.agent_scope_violation",
                ERROR,
                "docs/agent-governance/workflow-map.yaml",
                f"agent_if_authorised includes forbidden transition: {item}",
                "remove merge/done transitions from agent_if_authorised",
            )

    for key in [
        "human_approved_ticket",
        "active_isolated_branch",
        "committed_design_and_plan",
        "plan_review_or_explicit_pre_authorisation",
    ]:
        if key not in preconditions:
            add_finding(
                findings,
                "workflow.preconditions",
                ERROR,
                "docs/agent-governance/workflow-map.yaml",
                f"missing precondition: {key}",
                "restore mandatory preconditions for In Progress transition",
            )

    if re.search(r'source_of_truth:\s*"TODO:\s*jira\|github(\|tickets)?"', workflow):
        add_finding(
            findings,
            "workflow.unresolved_source_of_truth",
            WARNING if not strict_placeholders else ERROR,
            "docs/agent-governance/workflow-map.yaml",
            "source_of_truth still contains TODO placeholder (expected in uninstalled template baselines)",
            "set source_of_truth to jira, github, or tickets for a configured project",
        )

    notify("Checking for unresolved TODO placeholders ...")
    placeholder_files = [
        "AGENTS.md",
        ".github/copilot-instructions.md",
        ".agents/roles/business-analyst.md",
        ".agents/roles/developer.md",
        ".agents/roles/reviewer.md",
        ".agents/roles/tester.md",
        ".gitlab/merge_request_templates/Agent_Delivery.md",
        ".github/pull_request_template.md",
        "docs/implementation-planning-policy.md",
    ]
    for rel in placeholder_files:
        check_placeholders(findings, rel, files[rel], strict_placeholders)

    return findings


def summarize(findings: List[Finding]) -> Dict[str, int | str]:
    errors = sum(1 for finding in findings if finding.severity == ERROR)
    warnings = sum(1 for finding in findings if finding.severity == WARNING)
    return {
        "status": "FAIL" if errors else "PASS",
        "error_count": errors,
        "warning_count": warnings,
    }


def print_text(
    summary: Dict[str, int | str], findings: List[Finding], project_root: Path, strict: bool, log: Log
) -> None:
    errors = [f for f in findings if f.severity == ERROR]
    notes = [f for f in findings if f.severity != ERROR]

    log.line()
    if errors:
        print(f"ERRORS ({len(errors)}) - these break the governance rules; fix them first")
        by_path: Dict[str, List[Finding]] = {}
        for finding in errors:
            by_path.setdefault(finding.path, []).append(finding)
        for path, items in by_path.items():
            print(f"  {path}")
            for finding in items:
                print(f"    x [{finding.rule_id}] {finding.message}")
                print(f"      fix: {finding.remediation}")
        print()
    if notes:
        label = "ONBOARDING NOTES" if all(f.rule_id in ONBOARDING_WARNING_RULES for f in notes) else "WARNINGS"
        print(f"{label} ({len(notes)}) - advisory; resolve before agents are enabled")
        for finding in notes:
            print(f"    - [{finding.rule_id}] {finding.path}: {finding.message}")
            print(f"      fix: {finding.remediation}")
        print()

    print(f"Status: {summary['status']}")
    print(f"Errors: {summary['error_count']}  Warnings: {summary['warning_count']}")
    if errors:
        print(f"RESULT: FAIL - {len(errors)} error(s). Fix the items above, then run this check again.")
    else:
        print("RESULT: PASS - governance instructions are consistent.")
        if notes:
            print(
                f"  {len(notes)} note(s) remain about TODO placeholders. Resolve them, then run again with "
                "--strict-placeholders to make them errors."
            )
        print("Next steps:")
        print(f'  1. python scripts/check_project.py --project-dir "{project_root}"')
        print("  2. Continue with docs/onboarding/ in the project.")


def main() -> int:
    args = parse_args()
    log = Log(enabled=args.output == "text")
    project_root = Path(args.project_dir).resolve()
    log.banner(project_root, bool(args.strict_placeholders))
    if not project_root.is_dir():
        print(f"ERROR: project directory does not exist: {project_root}")
        log.line()
        log.line("RESULT: FAIL - nothing was checked. Pass the installed project folder with --project-dir.")
        return 2

    findings = validate(project_root, strict_placeholders=bool(args.strict_placeholders), progress=log.progress)
    summary = summarize(findings)
    if any(f.rule_id.endswith("missing_file") for f in findings):
        log.line("      stopped early: required files are missing, so the remaining checks were skipped")

    payload = {
        "summary": summary,
        "findings": [finding.as_dict() for finding in findings],
    }

    if args.output == "json":
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print_text(summary, findings, project_root, bool(args.strict_placeholders), log)

    return 1 if summary["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
