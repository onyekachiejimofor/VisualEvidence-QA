import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from release_gate import route
from audit import audit

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tasks=json.loads((ROOT/'data/annotations.json').read_text(encoding='utf-8'))
    def test_current_routes(self):
        q,g=route(self.tasks); self.assertEqual(g['decision'],'HOLD'); self.assertEqual(g['production_approved_tasks'],0)
        self.assertEqual(g['task_routes'],{'BLOCKED_STRUCTURE':0,'ADJUDICATE':2,'TARGETED_REVIEW':2,'STANDARD_REVIEW':11})
        self.assertEqual({r['task_id'] for r in q if r['status']=='ADJUDICATE'},{'OD11','OD17'})
    def test_injected_invalid_box(self):
        t=next(t for t in self.tasks if t['project']=='detection'); next(r for r in t['results'] if r['type']=='rectanglelabels')['value']['width']=101
        q,g=route(self.tasks); self.assertEqual(next(r['status'] for r in q if r['task_id']==t['id']),'BLOCKED_STRUCTURE')
    def test_injected_duplicate(self):
        self.tasks.append(copy.deepcopy(self.tasks[0])); q,g=route(self.tasks); self.assertTrue(g['structural_block_flags']); self.assertTrue(all(r['status']=='BLOCKED_STRUCTURE' for r in q))
    def test_injected_missing_rationale(self):
        t=next(t for t in self.tasks if t['project']=='preference'); t['results']=[r for r in t['results'] if r['type']!='textarea']; q,g=route(self.tasks)
        self.assertEqual(next(r['status'] for r in q if r['task_id']==t['id']),'BLOCKED_STRUCTURE')
