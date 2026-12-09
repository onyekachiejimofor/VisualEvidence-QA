"""Reproducible structural QA; no image-level accuracy claims. Standard library only."""
import argparse, collections, csv, itertools, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def choices(t):
    return [c for r in t['results'] if r['type']=='choices' for c in r['value']['choices']]

def notes(t):
    return ' '.join(s for r in t['results'] if r['type']=='textarea' for s in r['value']['text'])

def valid_box(r):
    try:
        v=r['value']; x,y,w,h=(v[k] for k in ('x','y','width','height'))
        return (all(math.isfinite(i) for i in (x,y,w,h)) and min(x,y)>=-1e-6 and min(w,h)>0 and max(x+w,y+h)<=100+1e-6 and v['rotation']==0 and r['image_rotation']==0 and r['original_width']>0 and r['original_height']>0 and len(v['rectanglelabels'])==1 and bool(v['rectanglelabels'][0]))
    except (KeyError, TypeError, ValueError): return False

def iou(a,b):
    x,y,w,h=(a[k] for k in ('x','y','width','height')); X,Y,W,H=(b[k] for k in ('x','y','width','height'))
    i=max(0,min(x+w,X+W)-max(x,X))*max(0,min(y+h,Y+H)-max(y,Y))
    return i/(w*h+W*H-i) if w*h+W*H-i else 0

def audit(tasks):
    groups=collections.Counter(); flags=[]; boxes=[]; prefs=[]; near=[]
    def flag(severity,code,tid,detail): flags.append(dict(severity=severity,code=code,task_ids=tid,detail=detail))
    if len({t['id'] for t in tasks})!=len(tasks): flag('BLOCK','duplicate_task_id','','Duplicate logical task ID.')
    for t in tasks:
        tid=t['id']; groups[t['project']]+=1; c=choices(t)
        if not t['manual'] or not t['results']: flag('BLOCK','annotation_structure',tid,'Missing or non-manual annotation.')
        if t['project']=='preference':
            if len(c)!=1 or c[0] not in ('A','B','Tie') or not notes(t).strip(): flag('BLOCK','preference_schema',tid,'Expected one valid choice and rationale.')
            prefs.append(dict(task_id=tid,asset_a=t['assets']['image_a'],asset_b=t['assets']['image_b'],criterion=t['context']['criteria'],preference=';'.join(c),rationale=notes(t)))
        elif t['project']=='detection':
            rr=[r for r in t['results'] if r['type']=='rectanglelabels']
            if not rr or not notes(t).strip(): flag('BLOCK','detection_schema',tid,'Missing boxes or rationale.')
            for n,r in enumerate(rr,1):
                v=r['value']; valid=valid_box(r)
                if not valid: flag('BLOCK','invalid_box',tid,f'Box {n} failed geometry validation.')
                boxes.append(dict(task_id=tid,asset=t['assets']['image'],box_id=f'{tid}-{n:03}',label=';'.join(v.get('rectanglelabels',[])),x_pct=v.get('x'),y_pct=v.get('y'),width_pct=v.get('width'),height_pct=v.get('height'),image_width=r.get('original_width'),image_height=r.get('original_height'),geometry_valid=valid))
            for (i,a),(j,b) in itertools.combinations(enumerate(rr,1),2):
                if valid_box(a) and valid_box(b) and a['value']['rectanglelabels']==b['value']['rectanglelabels']:
                    overlap=iou(a['value'],b['value'])
                    if overlap>=0.8: near.append(dict(task_id=tid,box_a=i,box_b=j,iou=round(overlap,6)))
            if 'Wall_Clock' in t['assets']['image'] and any(r['value']['rectanglelabels']==['Coin'] for r in rr): flag('REVIEW','filename_label_conflict',tid,'Original Coin label differs from source filename; review before release.')
            if 'depends on' in notes(t): flag('REVIEW','taxonomy_ambiguity',tid,'Support base inclusion is unresolved.')
        else: flag('BLOCK','unsupported_project',tid,'Project not in scope.')
    if near: flag('REVIEW','high_iou_pairs',';'.join(sorted({n['task_id'] for n in near})),f'{len(near)} same-class pairs require inspection.')
    dense=sum(b['task_id'] in ('OD18','OD19') for b in boxes)
    if boxes and dense/len(boxes)>.5: flag('REVIEW','class_concentration','OD18;OD19',f'{dense}/{len(boxes)} boxes from two dense scenes.')
    flag('HOLD','reference_coordinates_missing','','No independent exhaustive instance labels or reference coordinates; not training-release certified.')
    flag('HOLD','media_rights_pending','','Source assets and image-bearing screenshots require rights clearance before public redistribution.')
    summary=dict(tasks=len(tasks),projects=dict(groups),manual_tasks=sum(t['manual'] for t in tasks),completed_tasks=sum(bool(t['results']) for t in tasks),boxes=len(boxes),geometry_valid=sum(b['geometry_valid'] for b in boxes),box_counts=dict(collections.Counter(b['label'] for b in boxes)),preference_counts=dict(collections.Counter(p['preference'] for p in prefs)),rationales=sum(bool(notes(t).strip()) for t in tasks),distinct_asset_references=len({a for t in tasks for a in t['assets'].values()}),dense_scene_boxes=dense,high_iou_pairs=len(near),block_flags=sum(f['severity']=='BLOCK' for f in flags),review_flags=sum(f['severity']=='REVIEW' for f in flags),release_status='Portfolio pilot; training release HOLD')
    return summary, {'boxes':boxes,'preferences':prefs,'qa_issues':flags,'high_iou_pairs':near}

def write_csv(path, rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        elif path.stem=='high_iou_pairs': f.write('task_id,box_a,box_b,iou\n')

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,default=ROOT/'data/annotations.json'); p.add_argument('--out',type=Path,default=ROOT/'reports'); a=p.parse_args()
    tasks=json.loads(a.input.read_text(encoding='utf-8')); summary,tables=audit(tasks); a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'metrics.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for name,rows in tables.items(): write_csv(a.out/(name+'.csv'),rows)
    print(json.dumps(summary,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
