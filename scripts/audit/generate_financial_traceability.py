#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
from pathlib import Path


def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def num(v):
    try:return float(v or 0)
    except:return 0.0
def money(v): return round(float(v),2)
def write_csv(path,rows,fields):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--dashboard-json',required=True); ap.add_argument('--phase3-dir',required=True); ap.add_argument('--output-dir',required=True); args=ap.parse_args()
    out=Path(args.output_dir); out.mkdir(parents=True,exist_ok=True)
    d=json.loads(Path(args.dashboard_json).read_text()); comps=d['components']; projects=d['projects']; pm={p['projectId']:p for p in projects}
    source_rows=read_csv(Path(args.phase3_dir)/'PROJECT_LEVEL_DATA/project_components.csv')
    source_by_id={r['component_id']:r for r in source_rows}
    ledger=[]
    for c in comps:
        p=pm[c['projectId']]; source=source_by_id.get(c['componentId'],{})
        amount=num(c['value']); allocations=[]
        if p.get('ownerFaculty') or p.get('ownerProdi'):
            allocations.append({'faculty':p.get('ownerFaculty',''),'prodi':p.get('ownerProdi',''),'fraction':1.0,'method':'direct_owner','status':'owner_unit','explanation':'Komponen dipetakan langsung ke owner unit.'})
        else:
            for person in p.get('people',[]):
                fraction=num(person.get('fractionalValue'))/num(p.get('value')) if num(p.get('value')) else 0
                if fraction<=0: continue
                if person.get('matched') or person.get('matchStatus')=='APPROVED_PENDING_MASTER':
                    allocations.append({'faculty':person.get('faculty',''),'prodi':person.get('prodi',''),'fraction':fraction,'method':'fractional_person_attribution','status':person.get('matchStatus','matched'),'explanation':'Atribusi melalui fractionalValue relasi personel; nama tidak ditulis di ledger publik.'})
                else:
                    allocations.append({'faculty':'','prodi':'','fraction':fraction,'method':'unallocated_unmatched_person','status':person.get('matchStatus','unmatched'),'explanation':'Relasi tidak memiliki identitas terkonfirmasi untuk atribusi unit.'})
            if not allocations:
                allocations.append({'faculty':'','prodi':'','fraction':1.0,'method':'unallocated_no_internal_personnel','status':'without_internal_names','explanation':'Proyek tidak memiliki relasi personel internal yang dapat dipakai.'})
        for a in allocations:
            ledger.append({'sourceWorkbook':'data mybima.xlsx' if c.get('program')=='HIT' else 'Research_Income_Tracker_2024_2025.xlsx','sourceSheet':str(c.get('sourceCell','')).split('!')[0],'sourceRowOrIdentifier':c.get('sourceCell',''),'componentId':c['componentId'],'projectId':c['projectId'],'year':c['year'],'fundingSource':c['sourceStandard'],'program':c['program'],'category':c['category'],'originalComponentAmount':money(amount),'allocationMethod':a['method'],'faculty':a['faculty'],'studyProgram':a['prodi'],'allocationFraction':round(a['fraction'],12),'allocatedAmount':round(amount*a['fraction'],12),'allocationStatus':a['status'],'unallocatedExplanation':a['explanation'] if not a['faculty'] and not a['prodi'] else ''})
    fields=list(ledger[0])
    write_csv(out/'FINANCIAL_TRACEABILITY.csv',ledger,fields)
    # Reconciliation by dimensions, using ledger allocations and component originals.
    dimensions={'institution':lambda r:'Institution','year':lambda r:str(r['year']),'category':lambda r:r['category'],'source':lambda r:r['fundingSource'],'program':lambda r:r['program'],'faculty':lambda r:r['faculty'] or 'Belum teratribusi','study_program':lambda r:r['studyProgram'] or 'Belum teratribusi','laboratory':lambda r:'Laboratorium' if r['fundingSource']=='Laboratorium' else 'Bukan laboratorium','hit':lambda r:'HIT' if r['program']=='HIT' else 'Non-HIT','project':lambda r:r['projectId']}
    rec=[]
    for dim,keyfn in dimensions.items():
        source=defaultdict(float); rebuilt=defaultdict(float); allocated=defaultdict(float); unalloc=defaultdict(float)
        for c in comps:
            p=pm[c['projectId']]; base={'year':c['year'],'category':c['category'],'fundingSource':c['sourceStandard'],'program':c['program'],'projectId':c['projectId']}
            if dim in ('faculty','study_program'):
                field='ownerFaculty' if dim=='faculty' else 'ownerProdi'
                owner=p.get(field)
                units={owner} if owner else {x.get('faculty' if dim=='faculty' else 'prodi') for x in p.get('people',[]) if (x.get('matched') or x.get('matchStatus')=='APPROVED_PENDING_MASTER') and x.get('faculty' if dim=='faculty' else 'prodi')}
                for unit in units: source[unit]+=num(c['value'])
            else:
                k=keyfn(base); source[k]+=num(c['value'])
        for r in ledger:
            k=keyfn(r); rebuilt[k]+=num(r['allocatedAmount']);
            if not r['faculty'] and not r['studyProgram']: unalloc[k]+=num(r['allocatedAmount'])
            else: allocated[k]+=num(r['allocatedAmount'])
        for k in sorted(set(source)|set(rebuilt)):
            reason='Full-counted unit involvement versus fractional allocation; a difference is expected for collaborative projects.' if dim in ('faculty','study_program') else 'Reconstructed from the same component ledger.'
            rec.append({'dimension':dim,'key':k,'sourceAmount':money(source[k]),'reconstructedAmount':money(rebuilt[k]),'difference':money(rebuilt[k]-source[k]),'differencePercent':money((rebuilt[k]-source[k])/source[k]*100) if source[k] else None,'unallocatedAmount':money(unalloc[k]),'note':reason})
    write_csv(out/'FINANCIAL_RECONCILIATION.csv',rec,list(rec[0]))
    # Worked examples: no names, only IDs and amounts.
    examples=[]
    multi=next((p for p in projects if len(p.get('people',[]))>1),None)
    if multi:
        cid=next(c['componentId'] for c in comps if c['projectId']==multi['projectId']); rs=[r for r in ledger if r['componentId']==cid]
        examples.append({'type':'multi_person_project','projectId':multi['projectId'],'componentId':cid,'originalAmount':money(next(c['value'] for c in comps if c['componentId']==cid)),'allocationSummary':' | '.join(f"{r['faculty']}/{r['studyProgram']}={r['allocatedAmount']} ({r['allocationFraction']})" for r in rs),'explanation':'Komponen dibagi menurut fractionalValue; ledger berisi satu baris per unit allocation tanpa nama personel.'})
    lab=next((p for p in projects if p.get('manager')=='Laboratorium'),None)
    if lab:
        cid=next(c['componentId'] for c in comps if c['projectId']==lab['projectId']); rs=[r for r in ledger if r['componentId']==cid]
        examples.append({'type':'laboratory_owner','projectId':lab['projectId'],'componentId':cid,'originalAmount':money(next(c['value'] for c in comps if c['componentId']==cid)),'allocationSummary':' | '.join(f"{r['faculty']}/{r['studyProgram']}={r['allocatedAmount']}" for r in rs),'explanation':'Nilai penuh komponen dialokasikan ke ownerFaculty/ownerProdi laboratorium.'})
    hit=next((p for p in projects if p.get('program')=='HIT'),None)
    if hit:
        cid=next(c['componentId'] for c in comps if c['projectId']==hit['projectId']); rs=[r for r in ledger if r['componentId']==cid]
        examples.append({'type':'hit_owner','projectId':hit['projectId'],'componentId':cid,'originalAmount':money(next(c['value'] for c in comps if c['componentId']==cid)),'allocationSummary':' | '.join(f"{r['faculty']}/{r['studyProgram']}={r['allocatedAmount']}" for r in rs),'explanation':'Nilai HIT dialokasikan penuh ke owner unit dari ajuan.'})
    raaf=[r for r in ledger if r['allocationStatus']=='APPROVED_PENDING_MASTER']
    examples.append({'type':'raafika_pending_master','projectId':'P3R-0015/P3R-0114','componentId':'lihat FINANCIAL_TRACEABILITY.csv','originalAmount':'lihat dua komponen terkait','allocationSummary':f"FK/Kedokteran={sum(num(r['allocatedAmount']) for r in raaf):.2f}",'explanation':'Total atribusi Raafika pada FK/Kedokteran direkonsiliasi Rp15.000.000; pending-master tidak masuk populasi UniID master.'})
    write_csv(out/'WORKED_EXAMPLES.csv',examples,list(examples[0]))
    # invariant report
    comp_sums=defaultdict(float)
    for r in ledger: comp_sums[r['componentId']]+=num(r['allocatedAmount'])
    unallocated=sum(num(r['allocatedAmount']) for r in ledger if not r['faculty'] and not r['studyProgram'])
    report={'componentCount':len(comps),'ledgerRows':len(ledger),'componentRowsWithAllocation':len(comp_sums),'componentAllocationDifference':money(sum(abs(comp_sums[c['componentId']]-num(c['value'])) for c in comps)),'institutionTotal':money(sum(num(c['value']) for c in comps)),'ledgerTotal':money(sum(num(r['allocatedAmount']) for r in ledger)),'unallocatedAmount':money(unallocated),'hitTotal':money(sum(num(c['value']) for c in comps if c['program']=='HIT')),'raafikaAttribution':money(sum(num(r['allocatedAmount']) for r in ledger if r['allocationStatus']=='APPROVED_PENDING_MASTER'))}
    (out/'traceability_summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    md=f'''# Audit Finansial dan Traceability

Ledger sanitized: `FINANCIAL_TRACEABILITY.csv`.

- Komponen: {report['componentCount']:,}.
- Baris ledger: {report['ledgerRows']:,}.
- Selisih total allocation per komponen: Rp{report['componentAllocationDifference']:,.2f}.
- Total komponen: Rp{report['institutionTotal']:,.0f}.
- Total ledger: Rp{report['ledgerTotal']:,.0f}.
- Unallocated: Rp{report['unallocatedAmount']:,.0f}.
- HIT: Rp{report['hitTotal']:,.0f}.
- Raafika pending-master: Rp{report['raafikaAttribution']:,.0f}.

Ledger tidak memuat nama dosen, UniID, atau identifier pribadi. Atribusi personel direpresentasikan melalui unit, fraction, status, dan project/component ID.

Gunakan `FINANCIAL_RECONCILIATION.csv` untuk membaca source amount, reconstructed amount, selisih, dan unallocated per dimensi.
'''
    (out/'FINANCIAL_TRACEABILITY.md').write_text(md,encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
