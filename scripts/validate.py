#!/usr/bin/env python3
"""Offline validation of the maintained onboarding kit."""
from pathlib import Path
import json, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_NAME = 'validate.py'
SCRIPT_PURPOSE = 'Validate the maintained starter kit before building or releasing'
REQUIRED = [
    'docs/01_Team_Leader_Quick_Start.docx', 'docs/02_Technical_Implementation_Guide.docx',
    'template/AGENTS.md', 'template/docs/implementation-planning-policy.md',
    'template/docs/templates/implementation-design.md', 'template/docs/templates/implementation-plan.md',
    'template/docs/templates/task-metrics.json', 'template/scripts/validate_metrics.py',
    'template/docs/onboarding/04-smoke-test.md',
    'scripts/init_project.py', 'scripts/check_project.py', 'scripts/validate_instructions.py',
]


def kit_version():
    try:
        return (ROOT / 'VERSION').read_text(encoding='utf-8').strip() or 'dev'
    except OSError:
        return 'dev'


def banner():
    rule = '=' * 68
    print(rule)
    print(f' Agentic SDLC Starter Kit {kit_version()} | {SCRIPT_NAME}')
    print(f' {SCRIPT_PURPOSE}')
    print(rule)


def validate(quiet=False):
    """Run all maintainer checks. Returns 0 when everything passes, 1 otherwise."""
    def say(message):
        if not quiet:
            print(message, flush=True)

    errors = []
    say('[1/4] Checking required files ...')
    for f in REQUIRED:
        if not (ROOT / f).is_file():
            errors.append('Missing ' + f)
    say('[2/4] Checking template JSON files ...')
    for f in ROOT.joinpath('template').rglob('*.json'):
        try:
            json.loads(f.read_text(encoding='utf-8'))
        except (ValueError, OSError) as exc:
            errors.append(f'Invalid JSON {f}: {exc}')
    say('[3/4] Checking policy markers in template/AGENTS.md ...')
    agents = ROOT / 'template/AGENTS.md'
    policy = agents.read_text(encoding='utf-8') if agents.is_file() else ''
    for phrase in ['Ready for Delivery', 'feature branch', 'docs/designs/', 'docs/plans/', 'docs/agent-metrics/']:
        if phrase not in policy:
            errors.append('Policy missing ' + phrase)
    say('[4/4] Running the metrics and instruction validators on the template ...')
    validator = ROOT / 'template/scripts/validate_metrics.py'
    sample = ROOT / 'template/docs/examples/DEMO-123-metrics.json'
    if validator.exists() and sample.exists():
        result = subprocess.run([sys.executable, str(validator), str(sample)], capture_output=True, text=True)
        if result.returncode:
            errors.append('Metrics sample failed: ' + result.stdout + result.stderr)
    instruction_validator = ROOT / 'scripts/validate_instructions.py'
    if instruction_validator.exists():
        result = subprocess.run(
            [sys.executable, str(instruction_validator), '--project-dir', str(ROOT / 'template')],
            capture_output=True, text=True)
        if result.returncode:
            errors.append('Instruction validation failed: ' + result.stdout + result.stderr)
    if errors:
        print('\n'.join('FAIL: ' + e for e in errors))
        print()
        print(f'RESULT: FAIL - {len(errors)} problem(s). Fix them and run python scripts/{SCRIPT_NAME} again.')
        return 1
    print('PASS: required files, JSON, policy markers and metrics example')
    if not quiet:
        print('RESULT: PASS - the kit is valid. Next: python -m unittest discover -s tests, then python scripts/build.py')
    return 0


def main():
    banner()
    return validate()


if __name__ == '__main__':
    sys.exit(main())
