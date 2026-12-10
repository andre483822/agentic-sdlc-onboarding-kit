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
    parser = argparse.ArgumentParser(description="Validate instruction consistency invariants")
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
            remediation,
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


def validate(project_root: Path, strict_placeholders: bool) -> List[Finding]:
    findings: List[Finding] = []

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

    for rel in required_paths:
        rel_path = Path(rel)
        content = read_required(project_root / rel_path, findings, "required")
        files[rel] = content

    if any(finding.severity == ERROR and finding.rule_id.endswith("missing_file") for finding in findings):
        return findings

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


def print_text(summary: Dict[str, int | str], findings: List[Finding]) -> None:
    print(f"Status: {summary['status']}")
    print(f"Errors: {summary['error_count']}  Warnings: {summary['warning_count']}")
    if summary["status"] == "PASS" and summary["warning_count"]:
        print(
            "Note: warnings in PASS mode are advisory. For template baselines, onboarding placeholders "
            "are expected and should be resolved after kit installation in a target project."
        )
    for finding in findings:
        label = finding.severity.upper()
        if finding.severity == WARNING and finding.rule_id in ONBOARDING_WARNING_RULES:
            label = "ONBOARDING_NOTE"
        print(
            f"{label} {finding.rule_id} [{finding.path}]: {finding.message}\n"
            f"  remediation: {finding.remediation}"
        )


def main() -> int:
    args = parse_args()
    project_root = Path(args.project_dir).resolve()
    if not project_root.is_dir():
        print("ERROR: project directory does not exist")
        return 2

    findings = validate(project_root, strict_placeholders=bool(args.strict_placeholders))
    summary = summarize(findings)

    payload = {
        "summary": summary,
        "findings": [finding.as_dict() for finding in findings],
    }

    if args.output == "json":
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print_text(summary, findings)

    return 1 if summary["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
