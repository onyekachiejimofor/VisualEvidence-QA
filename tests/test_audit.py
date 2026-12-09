import unittest, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from audit import audit, valid_box, iou

class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks=json.loads((ROOT/'data/annotations.json').read_text(encoding='utf-8'))
        cls.metrics,cls.tables=audit(cls.tasks)
    def test_counts(self):
        self.assertEqual(self.metrics['tasks'],15)
        self.assertEqual(self.metrics['projects'],{'detection':10,'preference':5})
        self.assertEqual(self.metrics['boxes'],132)
        self.assertEqual(self.metrics['geometry_valid'],132)
        self.assertEqual(self.metrics['rationales'],15)
    def test_scope(self):
        self.assertEqual(set(self.tables),{'boxes','preferences','qa_issues','high_iou_pairs'})
        self.assertEqual(self.metrics['distinct_asset_references'],20)
    def test_semantic_flags(self):
        self.assertTrue(any(x['code']=='filename_label_conflict' and x['task_ids']=='OD17' for x in self.tables['qa_issues']))
    def test_geometry(self):
        box={'value':{'x':0,'y':0,'width':100,'height':100,'rotation':0,'rectanglelabels':['Box']},'image_rotation':0,'original_width':100,'original_height':100}
        self.assertTrue(valid_box(box)); box['value']['width']=101; self.assertFalse(valid_box(box))
    def test_iou(self):
        a={'x':0,'y':0,'width':10,'height':10}; b={'x':5,'y':0,'width':10,'height':10}
        self.assertAlmostEqual(iou(a,b),1/3); self.assertEqual(iou(a,a),1)
if __name__=='__main__': unittest.main()
