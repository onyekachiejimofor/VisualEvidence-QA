"""Task-level review routing from the structural audit. No automatic semantic approval."""
import argparse, csv, json
from pathlib import Path
from audit import audit, ROOT


def route(tasks):
    metrics, tables = audit(tasks)
    queue = []
    instructions = {
        'filename_label_conflict': 'Adjudicate source class against visible evidence; preserve original.',
        'taxonomy_ambiguity': 'Agree support/accessory policy and review box.',
        'class_concentration': 'Independently verify count and visible boundaries; expand independent scenes.',
        'high_iou_pairs': 'Inspect potential duplicate boxes.',
    }
    global_block = any(f['severity']=='BLOCK' and not f['task_ids'] for f in tables['qa_issues'])
    for t in tasks:
        tid=t['id']
        flags=[f for f in tables['qa_issues'] if tid in f['task_ids'].split(';')]
        blocks=[f for f in flags if f['severity']=='BLOCK']
        reviews=[f for f in flags if f['severity']=='REVIEW']
        if blocks or global_block:
            priority=1; status='BLOCKED_STRUCTURE'; action='Correct structural failures and rerun audit.'
        elif any(f['code'] in ('filename_label_conflict','taxonomy_ambiguity') for f in reviews):
            priority=2; status='ADJUDICATE'; action=' '.join(instructions.get(f['code'],f['detail']) for f in reviews)
        elif reviews:
            priority=3; status='TARGETED_REVIEW'; action=' '.join(instructions.get(f['code'],f['detail']) for f in reviews)
        else:
            priority=4; status='STANDARD_REVIEW'; action=('Verify classes, missed instances and visible boundaries.' if t['project']=='detection' else 'Verify criterion alignment and evidence-specific rationale.')
        queue.append(dict(task_id=tid,workstream=t['project'],priority=priority,status=status,issue_codes=';'.join(f['code'] for f in flags),next_action=action,production_approved=False))
    queue.sort(key=lambda r:(r['priority'],r['task_id']))
    counts={s:sum(r['status']==s for r in queue) for s in ('BLOCKED_STRUCTURE','ADJUDICATE','TARGETED_REVIEW','STANDARD_REVIEW')}
    return queue,dict(decision='HOLD',reason='Independent semantic review, representative coverage and source rights clearance pending.',structural_block_flags=metrics['block_flags'],task_routes=counts,production_approved_tasks=0,total_tasks=len(tasks))


def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,default=ROOT/'data/annotations.json'); p.add_argument('--out',type=Path,default=ROOT/'reports'); a=p.parse_args()
    queue,decision=route(json.loads(a.input.read_text(encoding='utf-8'))); a.out.mkdir(parents=True,exist_ok=True)
    with (a.out/'review_queue.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['task_id','workstream','priority','status','issue_codes','next_action','production_approved']); w.writeheader(); w.writerows(queue)
    (a.out/'release_gate.json').write_text(json.dumps(decision,indent=2)+'\n',encoding='utf-8'); print(json.dumps(decision,indent=2))

if __name__=='__main__': main()
