#!/usr/bin/env python3
"""Deterministic distribution archive containing starter files and tooling."""
from pathlib import Path
import zipfile,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate import validate

INCLUDED_ROOT_SCRIPTS=(
 'init_project.py',
 'check_project.py',
 'validate_instructions.py',
)

def banner(version):
 rule='='*68
 print(rule)
 print(f' Agentic SDLC Starter Kit {version} | build.py')
 print(' Build the deterministic starter ZIP and its SHA-256 checksum')
 print(rule)

def build():
 version=(ROOT/'VERSION').read_text().strip()
 banner(version)
 print('[1/3] Validating the kit ...')
 if validate(quiet=True):
  print();print('RESULT: FAIL - validation failed, no ZIP was built. Run python scripts/validate.py for details.');return 1
 if not version or any(c not in '0123456789.' for c in version):raise ValueError('Invalid VERSION')
 target=ROOT/'dist'/f'agentic-sdlc-starter-v{version}.zip'
 target.parent.mkdir(exist_ok=True)
 template_paths=sorted(
  p for p in (ROOT/'template').rglob('*')
  if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'
 )
 script_paths=sorted(
  p for p in (ROOT/'scripts'/name for name in INCLUDED_ROOT_SCRIPTS)
  if p.is_file()
 )
 paths=[(p,p.relative_to(ROOT/'template').as_posix()) for p in template_paths]
 paths += [(p,p.relative_to(ROOT).as_posix()) for p in template_paths+script_paths]
 paths.append((ROOT/'VERSION','VERSION'))  # lets adopter scripts show the kit version
 print(f'[2/3] Packaging {len(paths)} files ...')
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p,arcname in paths:
   info=zipfile.ZipInfo(arcname,date_time=(1980,1,1,0,0,0))
   info.compress_type=zipfile.ZIP_DEFLATED
   info.external_attr=0o644<<16
   data=p.read_bytes()
   if b'\0' not in data:data=data.replace(b'\r\n',b'\n')  # same bytes on Windows and Linux builds
   z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 print('[3/3] Writing checksum ...')
 digest=hashlib.sha256(target.read_bytes()).hexdigest()
 (target.parent/(target.name+'.sha256')).write_text(f'{digest}  {target.name}\n')
 print(f'Built {target} ({len(paths)} files)')
 print(f'SHA-256: {digest}')
 print();print(f'RESULT: PASS - built {target.name} and {target.name}.sha256 in {target.parent}.');return 0
if __name__=='__main__':sys.exit(build())
