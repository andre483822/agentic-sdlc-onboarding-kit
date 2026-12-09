#!/usr/bin/env python3
"""Offline validation of the maintained onboarding kit."""
from pathlib import Path
import json, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
REQUIRED=[
 'docs/01_Team_Leader_Quick_Start.docx','docs/02_Technical_Implementation_Guide.docx',
 'template/AGENTS.md','template/docs/implementation-planning-policy.md',
 'template/docs/templates/implementation-design.md','template/docs/templates/implementation-plan.md',
 'template/docs/templates/task-metrics.json','template/scripts/validate_metrics.py',
 'template/docs/onboarding/04-smoke-test.md',
 'scripts/init_project.py','scripts/check_project.py','scripts/validate_instructions.py',
]
def validate():
 errors=[]
 for f in REQUIRED:
  if not (ROOT/f).is_file(): errors.append('Missing '+f)
 for f in ROOT.joinpath('template').rglob('*.json'):
  try: json.loads(f.read_text(encoding='utf-8'))
  except (ValueError,OSError) as exc: errors.append(f'Invalid JSON {f}: {exc}')
 policy=(ROOT/'template/AGENTS.md').read_text(encoding='utf-8')
 for phrase in ['Ready for Delivery','feature branch','docs/designs/','docs/plans/','docs/agent-metrics/']:
  if phrase not in policy: errors.append('Policy missing '+phrase)
 validator=ROOT/'template/scripts/validate_metrics.py'
 sample=ROOT/'template/docs/examples/DEMO-123-metrics.json'
 if validator.exists() and sample.exists():
  result=subprocess.run([sys.executable,str(validator),str(sample)],capture_output=True,text=True)
  if result.returncode: errors.append('Metrics sample failed: '+result.stdout+result.stderr)
 instruction_validator=ROOT/'scripts/validate_instructions.py'
 if instruction_validator.exists():
  result=subprocess.run([sys.executable,str(instruction_validator),'--project-dir',str(ROOT/'template')],capture_output=True,text=True)
  if result.returncode: errors.append('Instruction validation failed: '+result.stdout+result.stderr)
 if errors:
  print('\n'.join('FAIL: '+e for e in errors));return 1
 print('PASS: required files, JSON, policy markers and metrics example');return 0
if __name__=='__main__':sys.exit(validate())
