#!/usr/bin/env python3
from __future__ import annotations
import argparse,json
from collections import Counter
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--dashboard-json',required=True); args=ap.parse_args()
    d=json.loads(Path(args.dashboard_json).read_text())
    projects=d['projects']; comps=d['components']; rel=[x for p in projects for x in p.get('people',[])]
    assert len({p['projectId'] for p in projects})==len(projects), 'duplicate projectId'
    assert len({c['componentId'] for c in comps})==len(comps), 'duplicate componentId'
    ids={p['projectId'] for p in projects}; assert all(c['projectId'] in ids for c in comps), 'orphan component'
    assert all(c['value']>=0 for c in comps), 'negative component value'
    assert len(projects)>0 and len(comps)>0, 'empty production snapshot'
    pending=[x for x in rel if x.get('matchStatus')=='APPROVED_PENDING_MASTER']
    assert all(x.get('pendingUniID')=='Rsd554' and x.get('faculty')=='FK' and x.get('prodi')=='Kedokteran' for x in pending), 'invalid pending-master exception'
    print(json.dumps({'status':'PASS','projects':len(projects),'components':len(comps),'relationships':len(rel),'pendingRelations':len(pending)},ensure_ascii=False))
if __name__=='__main__': main()
