#!/usr/bin/env python3
"""Deterministic distribution archive containing ONLY project starter files."""
from pathlib import Path
import zipfile,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate import validate

def build():
 if validate():return 1
 version=(ROOT/'VERSION').read_text().strip()
 if not version or any(c not in '0123456789.' for c in version):raise ValueError('Invalid VERSION')
 target=ROOT/'dist'/f'agentic-sdlc-starter-v{version}.zip'
 target.parent.mkdir(exist_ok=True)
 paths=sorted(p for p in (ROOT/'template').rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p in paths:
   info=zipfile.ZipInfo(p.relative_to(ROOT/'template').as_posix(),date_time=(1980,1,1,0,0,0))
   info.compress_type=zipfile.ZIP_DEFLATED
   info.external_attr=0o644<<16
   z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 digest=hashlib.sha256(target.read_bytes()).hexdigest()
 (target.parent/(target.name+'.sha256')).write_text(f'{digest}  {target.name}\n')
 print(f'Built {target} ({len(paths)} files)');return 0
if __name__=='__main__':sys.exit(build())
