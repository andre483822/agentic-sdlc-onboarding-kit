import unittest,sys,zipfile,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ReleaseTests(unittest.TestCase):
 def test_build(self):
  r=subprocess.run([sys.executable,str(ROOT/'scripts/build.py')],capture_output=True,text=True)
  self.assertEqual(r.returncode,0,r.stdout+r.stderr)
  v=(ROOT/'VERSION').read_text().strip()
  p=ROOT/'dist'/f'agentic-sdlc-starter-v{v}.zip'
  with zipfile.ZipFile(p) as z:
   names=z.namelist()
   self.assertIn('AGENTS.md',names)
   self.assertIn('docs/templates/implementation-plan.md',names)
   self.assertNotIn('scripts/build.py',names)
   self.assertNotIn('01_Team_Leader_Quick_Start.docx',names)
 def test_policy(self):
  s=(ROOT/'template/AGENTS.md').read_text()
  self.assertIn('Ready for Delivery',s)
  self.assertIn('human_review_required',s)
  self.assertIn('docs/agent-metrics/',s)
if __name__=='__main__':unittest.main()
