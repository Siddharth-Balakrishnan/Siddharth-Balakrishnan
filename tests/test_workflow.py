import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import validate_generated

class WorkflowTests(unittest.TestCase):
    def test_workflow_contract(self):
        y=(ROOT/'.github/workflows/refresh-profile.yml').read_text()
        self.assertIn("cron: '17 */6 * * *'",y)
        self.assertIn('workflow_dispatch:',y)
        self.assertIn('contents: write',y)
        self.assertIn('cancel-in-progress: false',y)
        self.assertIn('GH_READ_TOKEN: ${{ secrets.PROFILE_READ_TOKEN || github.token }}',y)
        self.assertIn('python3 scripts/validate_generated.py',y)
        self.assertIn('git add -- assets/generated/stats.svg assets/generated/contribution-rack.svg',y)
        self.assertNotIn('git add .',y)
        self.assertNotIn('--force',y)
        try:
            import yaml
        except ImportError:
            return
        doc=yaml.load(y,Loader=yaml.BaseLoader)
        self.assertEqual(doc['name'],'Refresh Developer Console')
        self.assertIn('schedule',doc['on'])
        self.assertIn('workflow_dispatch',doc['on'])
        self.assertEqual(doc['permissions'],{'contents':'write'})
        self.assertEqual(doc['jobs']['refresh']['runs-on'],'ubuntu-latest')

    def test_generated_validation_and_tamper(self):
        self.assertEqual(len(validate_generated.validate()),64)
        with tempfile.TemporaryDirectory() as d:
            stats=Path(d)/'stats.svg';rack=Path(d)/'contribution-rack.svg'
            stats.write_bytes((ROOT/'assets/generated/stats.svg').read_bytes())
            rack.write_bytes((ROOT/'assets/generated/contribution-rack.svg').read_bytes())
            original=validate_generated.FILES
            try:
                validate_generated.FILES=[stats,rack]
                self.assertEqual(len(validate_generated.validate()),64)
                rack.write_text(rack.read_text().replace('profile-data-sha256:','profile-data-sha256:0',1))
                with self.assertRaises(ValueError):validate_generated.validate()
            finally:validate_generated.FILES=original

if __name__=='__main__':unittest.main()
