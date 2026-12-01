#!/usr/bin/env python3
"""Bangun snapshot JSON dasbor dari keluaran revisi Phase 3 terbaru."""
from __future__ import annotations
import csv, json, re, hashlib, os
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from openpyxl import load_workbook
from scripts.pipeline.hit_participation import (
    build_master_indexes,
    build_participation_person,
    match_member_group,
    resolve_person,
    summarize_faculty_participation,
)

ROOT=Path(__file__).resolve().parents[2]
REV=Path(os.environ.get('PIPELINE_OUTPUT_DIR', ROOT/'data/processed/phase3')).resolve()
INPUT=Path(os.environ.get('PIPELINE_INPUT_DIR', ROOT/'data/raw')).resolve()
OUT=Path(os.environ.get('PIPELINE_PRODUCTION_DIR', ROOT/'data/processed/dashboard')).resolve()
OUT.mkdir(parents=True,exist_ok=True)
REFERENCE=Path(os.environ.get('PIPELINE_REFERENCE_DIR', ROOT/'data/reference')).resolve()
HIT_AUDIT_OUT=REV.parent/'hit_participation_audit'
HIT_AUDIT_OUT.mkdir(parents=True,exist_ok=True)


def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def n(v):
    try:return int(round(float(v or 0)))
    except:return 0
def f(v):
    try:return float(v or 0)
    except:return 0.0
def metric(v):
    try:return float(v) if str(v).strip() else None
    except:return None
def clean(v, fallback='Belum teridentifikasi'):
    v=re.sub(r'\s+',' ',str(v or '')).strip()
    return v or fallback
PENDING_MASTER_OVERRIDES=json.loads((REFERENCE/'approved_pending_master_overrides.json').read_text(encoding='utf-8'))
PENDING_MASTER_BY_LINK={(r['projectId'],clean(r['extractedName']).lower()):r for r in PENDING_MASTER_OVERRIDES}

def source_label(funder, manager):
    funder=clean(funder,'')
    if funder: return funder
    if clean(manager,'').lower()=='laboratorium': return 'Laboratorium'
    return 'Belum teridentifikasi'

LAB_FACULTY_BY_UNIT={
    'Arsitektur':'FT',
    'FKIP':'FKIP',
    'Farmasi':'FF',
    'Fisioterapi':'FIK',
    'Ilmu Gizi':'FIK',
    'Kedokteran':'FK',
    'Kesehatan Masyarakat':'FIK',
    'Pendidikan Bahasa dan Sastra Indonesia':'FKIP',
    'Pendidikan Biologi':'FKIP',
    'Psikologi':'Fapsi',
    'Teknik Mesin':'FT',
    'Teknik Sipil':'FT',
}
LAB_CANONICAL_PRODI={
    'Arsitektur':'Program Studi Arsitektur',
    'FKIP':'FKIP',
    'Farmasi':'Program Studi Farmasi',
    'Fisioterapi':'Program Studi Fisioterapi',
    'Ilmu Gizi':'Program Studi Ilmu Gizi',
    'Kedokteran':'Program Studi Pendidikan Dokter',
    'Kesehatan Masyarakat':'Program Studi Kesehatan Masyarakat',
    'Pendidikan Bahasa dan Sastra Indonesia':'Program Studi Pendidikan Bahasa dan Sastra Indonesia',
    'Pendidikan Biologi':'Program Studi Pendidikan Biologi',
    'Psikologi':'Program Studi Psikologi',
    'Teknik Mesin':'Program Studi Teknik Mesin',
    'Teknik Sipil':'Program Studi Teknik Sipil',
}

HIT_FACULTY={
    'Agama Islam':'FAI','Ekonomi dan Bisnis':'FEB','Farmasi':'FF',
    'Geografi':'FG','Hukum':'FHIP','Kedokteran':'FK',
    'Kedokteran Gigi':'FKG','Psikologi':'Fapsi','Teknik':'FT',
}
HIT_STATUSES={'Disetujui','Laporan','Monev','Revisi Laporan','Selesai'}

def hit_rows():
    workbook=load_workbook(INPUT/'data mybima.xlsx',read_only=True,data_only=True)
    member_sheet=workbook['2_Anggota_Dosen']
    member_records=member_sheet.iter_rows(values_only=True)
    member_index={name:i for i,name in enumerate(next(member_records))}
    member_groups=defaultdict(list)
    for row in member_records:
        if not row or len(row)<len(member_index): continue
        group_id=clean(row[member_index['ID Ajuan']],'')
        if not group_id: continue
        member_groups[group_id].append({
            'name':clean(row[member_index['Nama']],'Nama belum tersedia'),
            'identifier':clean(row[member_index['NIK']],'')
        })
    master_sheet=load_workbook(INPUT/'Master Data Author UMS.xlsx',read_only=True,data_only=True)['Master Data Author UMS']
    master_records=master_sheet.iter_rows(values_only=True)
    master_headers=list(next(master_records))
    master_rows=[dict(zip(master_headers,row)) for row in master_records if any(v is not None for v in row)]
    alias_rows=rows(REFERENCE/'user_confirmed_name_overrides.csv')
    aliases={r.get('raw_name',''):r.get('UniID/synthetic ID','') for r in alias_rows}
    indexes=build_master_indexes(master_rows,aliases)
    audit=[]
    sheet=workbook['1_Ajuan']
    records=sheet.iter_rows(values_only=True)
    index={name:i for i,name in enumerate(next(records))}
    result=[]
    for row in records:
        submitted=row[index['Tgl Ajuan']]
        year=submitted.year if isinstance(submitted,date) else 0
        period=clean(row[index['Periode']],'')
        status=clean(row[index['Status']],'')
        if year not in (2024,2025) or status not in HIT_STATUSES: continue
        faculty_raw=clean(row[index['Fakultas']])
        hit_id=str(row[index['ID']])
        title=clean(row[index['Judul']],'Judul belum tersedia')
        lead_name=clean(row[index['Ketua']],'Nama belum tersedia')
        lead_identifier=clean(row[index['NIK Ketua']],'')
        lead_resolution=resolve_person(lead_identifier,lead_name,indexes)
        verified={}
        audit.append({
            'hitProjectId':f'HIT-{hit_id}','sourceRole':'ketua','rawName':lead_name,
            'rawIdentifier':lead_identifier,'resolutionStatus':lead_resolution['status'],
            'matchedUniID':lead_resolution.get('UniID') or '',
            'memberGroupStatus':'not_applicable'
        })
        member_group={'status':'unmatched','groupId':None}
        if lead_resolution.get('record'):
            rec=lead_resolution['record']
            if not rec.get('Fakultas'): rec=dict(rec); rec['Fakultas']=HIT_FACULTY.get(faculty_raw,faculty_raw)
            person=build_participation_person(rec,'HIT',f'HIT-{hit_id}','ketua')
            verified[person['personKey']]=person
            member_group=match_member_group(lead_resolution['UniID'],title,member_groups)
        if member_group['status']=='matched':
            for member in member_groups[member_group['groupId']]:
                resolution=resolve_person(member['identifier'],member['name'],indexes)
                audit.append({
                    'hitProjectId':f'HIT-{hit_id}','sourceRole':'anggota','rawName':member['name'],
                    'rawIdentifier':member['identifier'],'resolutionStatus':resolution['status'],
                    'matchedUniID':resolution.get('UniID') or '',
                    'memberGroupStatus':member_group['status']
                })
                if resolution.get('record'):
                    rec=resolution['record']
                    if not rec.get('Fakultas'): rec=dict(rec); rec['Fakultas']=HIT_FACULTY.get(faculty_raw,faculty_raw)
                    person=build_participation_person(rec,'HIT',f'HIT-{hit_id}','anggota')
                    verified[person['personKey']]=person
        elif lead_resolution.get('record'):
            audit.append({
                'hitProjectId':f'HIT-{hit_id}','sourceRole':'anggota_group','rawName':'',
                'rawIdentifier':'','resolutionStatus':'not_resolved',
                'matchedUniID':'','memberGroupStatus':member_group['status']
            })
        result.append({
            'id':hit_id,'year':year,'period':period,
            'title':title,
            'lead':lead_name,
            'leadNik':lead_identifier or '—',
            'faculty':HIT_FACULTY.get(faculty_raw,faculty_raw),
            'facultyRaw':faculty_raw,'prodi':clean(row[index['Prodi']]),
            'scheme':clean(row[index['Nama Skema']],clean(row[index['Skema']],'HIT')),
            'researchType':clean(row[index['Jenis Penelitian']],'—'),
            'status':status,'approvedValue':n(row[index['Dana Disetujui']]),
            'proposedValue':n(row[index['Usulan Dana Total']] or row[index['Usulan Dana']]),
            'sdg':clean(row[index['SDG Utama']],'—'),'people':list(verified.values()),
            'memberGroupStatus':member_group['status'],
            'verifiedLecturerCount':len(verified),
        })
    assert len(result)==178 and sum(x['approvedValue'] for x in result)==6668674500
    audit_fields=['hitProjectId','sourceRole','rawName','rawIdentifier','resolutionStatus','matchedUniID','memberGroupStatus']
    with (HIT_AUDIT_OUT/'hit_identity_audit_private.csv').open('w',encoding='utf-8-sig',newline='') as fobj:
        writer=csv.DictWriter(fobj,fieldnames=audit_fields);writer.writeheader();writer.writerows(audit)
    summary={
        'eligibleProjects':len(result),
        'projectsWithVerifiedLecturers':sum(bool(x['people']) for x in result),
        'projectsWithMatchedMemberGroup':sum(x['memberGroupStatus']=='matched' for x in result),
        'verifiedProjectPersonRelations':sum(len(x['people']) for x in result),
        'uniqueVerifiedLecturers':len({x['personKey'] for r in result for x in r['people']}),
        'unmatchedIdentityRows':sum(r['resolutionStatus']=='unmatched' for r in audit),
        'ambiguousIdentityRows':sum(r['resolutionStatus']=='ambiguous_name' for r in audit),
        'unresolvedMemberGroups':sum(x['memberGroupStatus']!='matched' for x in result),
    }
    (HIT_AUDIT_OUT/'hit_identity_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    return result

def main():
    comp_all=rows(REV/'PROJECT_LEVEL_DATA'/'project_components.csv')
    comps=[]
    for r in comp_all:
        if clean(r['Masuk Aggregated?'],'').lower()!='ya': continue
        cat={'Industry':'Industri','Non Industry':'Non-Industri'}.get(clean(r['Kategori Agregat'],''),'Belum diklasifikasi')
        raw=source_label(r['Lembaga Pemberi Dana'],r['Unit Pengelola'])
        std=raw
        note='Label sumber terstandar dari teks sumber.'
        if std=='Laboratorium': note='Pendapatan pengguna laboratorium; nama pemberi dana tidak tersedia pada sumber.'
        if std.upper()=='DPPM': note='DPPM tercatat pada sumber; peran sebagai pemberi dana akhir belum diverifikasi.'
        comps.append({'componentId':r['component_id'],'projectId':r['project_id'],'year':n(r['Tahun']),'month':clean(r['Bulan'],'—'),'manager':clean(r['Unit Pengelola']),'subject':clean(r['THE Subject Area'],'Belum terpetakan'),'program':clean(r['Skema Pendanaan']),'sourceRaw':raw,'sourceStandard':std,'sourceNote':note,'category':cat,'value':n(r['Jumlah Dana (IDR)']),'sourceCell':clean(r['Kolom Sumber'],'—')})
    valid_ids={x['projectId'] for x in comps}
    project_rows=rows(REV/'PROJECT_LEVEL_DATA'/'project_level.csv')
    links_all=rows(REV/'PROJECT_LECTURER_LINKS'/'project_lecturer_links.csv')
    research_by_id={r['UniID']:r for r in rows(REV/'REVISED_ANALYSIS'/'lecturer_funding_summary.csv') if r.get('UniID')}
    links_by=defaultdict(list)
    for r in links_all:
        if r['project_id'] not in valid_ids: continue
        pending=PENDING_MASTER_BY_LINK.get((r['project_id'],clean(r.get('extracted_name')).lower()))
        if pending:
            source_key=f"PENDING-{pending['pendingUniID']}"
            public_key='PERSON-'+hashlib.sha256(source_key.encode()).hexdigest()[:12].upper()
            links_by[r['project_id']].append({'personKey':public_key,'uniID':pending['pendingUniID'],'name':pending['name'],'faculty':pending['faculty'],'prodi':pending['prodi'],'personType':'approved pending master','matchStatus':pending['matchStatus'],'matched':False,'pendingUniID':pending['pendingUniID'],'fractionalValue':f(r.get('allocated_to_matched')),'hIndex':None,'scholarlyOutput':None,'citations':None,'paper2024':None,'paper2025':None})
            continue
        matched=r['match_status'].startswith('matched') and bool(r.get('UniID'))
        source_key=r.get('UniID') or f"UNMATCHED-{clean(r.get('extracted_name'))}"
        public_key='PERSON-'+hashlib.sha256(source_key.encode()).hexdigest()[:12].upper()
        research=research_by_id.get(r.get('UniID'),{}) if matched else {}
        links_by[r['project_id']].append({'personKey':public_key,'uniID':r.get('UniID','') if matched else '','name':clean(r.get('matched_name') if matched else r.get('extracted_name'),'Nama belum terpetakan'),'faculty':clean(r.get('faculty'),'Belum terpetakan') if matched else 'Belum terpetakan','prodi':clean(r.get('prodi'),'Belum terpetakan') if matched else 'Belum terpetakan','personType':clean(r.get('person_type'),'Belum terverifikasi'),'matchStatus':r['match_status'],'matched':matched,'pendingUniID':None,'fractionalValue':f(r.get('allocated_to_matched')) if matched else f(r.get('unallocated_fraction')),'hIndex':metric(research.get('h-index')),'scholarlyOutput':metric(research.get('Scholarly Output (kumulatif)')),'citations':metric(research.get('Citations (kumulatif)')),'paper2024':metric(research.get('Paper 2024')),'paper2025':metric(research.get('Paper 2025'))})
    component_by=defaultdict(list)
    for c in comps: component_by[c['projectId']].append(c)
    projects=[]
    for r in project_rows:
        pid=r['project_id']
        if pid not in valid_ids: continue
        cs=component_by[pid]; people=links_by.get(pid,[])
        value=sum(x['value'] for x in cs)
        manager=clean(r['unit_pengelola'])
        owner_unit=clean(r['prodi_unit'],'') if manager=='Laboratorium' else ''
        owner_faculty=LAB_FACULTY_BY_UNIT.get(owner_unit,'') if owner_unit else ''
        owner_prodi=LAB_CANONICAL_PRODI.get(owner_unit,'') if owner_unit else ''
        if manager=='Laboratorium' and (not owner_faculty or not owner_prodi):
            raise ValueError(f'Unit laboratorium belum memiliki pemetaan fakultas/prodi: {owner_unit!r} ({pid})')
        faculties=[owner_faculty] if owner_faculty else (sorted(set(x['faculty'] for x in people)) or ['Belum terpetakan'])
        prodis=[owner_prodi] if owner_prodi else (sorted(set(x['prodi'] for x in people)) or ['Belum terpetakan'])
        projects.append({'projectId':pid,'year':n(r['year']),'title':clean(r['title'],'Judul belum tersedia'),'manager':manager,'subject':clean(r['the_subject_area'],'Belum terpetakan'),'program':clean(r['scheme']),'sourceRaw':source_label(r['funder'],r['unit_pengelola']),'sourceStandard':source_label(r['funder'],r['unit_pengelola']),'categories':sorted(set(x['category'] for x in cs)),'value':value,'componentCount':len(cs),'people':people,'internalPeopleNames':[x['name'] for x in people],'faculties':faculties,'prodis':prodis,'ownerFaculty':owner_faculty,'ownerProdi':owner_prodi})
    hit=hit_rows()
    for r in hit:
        pid=f"HIT-{r['id']}"
        comps.append({'componentId':f'{pid}-DANA','projectId':pid,'year':r['year'],'month':'—','manager':'DPPM','subject':'Belum terpetakan','program':'HIT','sourceRaw':'HIT','sourceStandard':'HIT','sourceNote':'Dana hibah internal HIT.','category':'Non-Industri','value':r['approvedValue'],'sourceCell':f"1_Ajuan!ID={r['id']}"})
        projects.append({'projectId':pid,'year':r['year'],'title':r['title'],'manager':'DPPM','subject':'Belum terpetakan','program':'HIT','sourceRaw':'HIT','sourceStandard':'HIT','categories':['Non-Industri'],'value':r['approvedValue'],'componentCount':1,'people':r['people'],'internalPeopleNames':[x['name'] for x in r['people']],'faculties':[r['faculty']],'prodis':[r['prodi']],'ownerFaculty':r['faculty'],'ownerProdi':r['prodi'],'status':r['status'],'participationSource':'HIT','memberGroupStatus':r['memberGroupStatus']})
    (OUT/'hit_projects.json').write_text(json.dumps(hit,ensure_ascii=False,indent=2),encoding='utf-8')
    annual=[]
    for y in (2024,2025):
        yc=[x for x in comps if x['year']==y]
        annual.append({'year':y,'total':sum(x['value'] for x in yc),'industry':sum(x['value'] for x in yc if x['category']=='Industri'),'nonIndustry':sum(x['value'] for x in yc if x['category']=='Non-Industri'),'unclassified':sum(x['value'] for x in yc if x['category']=='Belum diklasifikasi')})
    metrics=json.loads((REV/'MATCHING_QA'/'qa_metrics.json').read_text())
    pending_master_value=sum(x['fractionalValue'] for p in projects for x in p['people'] if x['matchStatus']=='APPROVED_PENDING_MASTER')
    old_profiles={r['faculty']:r for r in rows(REV/'REVISED_ANALYSIS'/'faculty_analysis.csv') if r.get('faculty')}
    master_rows=[]
    master_sheet=load_workbook(INPUT/'Master Data Author UMS.xlsx',read_only=True,data_only=True)['Master Data Author UMS']
    master_records=master_sheet.iter_rows(values_only=True); master_headers=list(next(master_records))
    for row in master_records:
        if any(v is not None for v in row): master_rows.append(dict(zip(master_headers,row)))
    master_counts=defaultdict(set)
    for row in master_rows:
        uid=clean(row.get('UniID'),''); faculty=clean(row.get('Fakultas'),'')
        if uid and faculty: master_counts[faculty].add(uid)
    # Tambahkan dosen terverifikasi user yang tidak ada di master Excel ke denominator
    override_rows_all=rows(REFERENCE/'user_confirmed_name_overrides.csv')
    synthetic_added=[]
    all_master_uids={u.lower() for s in master_counts.values() for u in s}
    for ov in override_rows_all:
        uid=clean(ov.get('UniID/synthetic ID'),'')
        fak=clean(ov.get('Fakultas'),'')
        ptype=clean(ov.get('person_type'),'')
        mstatus=clean(ov.get('master_status'),'')
        if not uid or not fak: continue
        if ptype=='non-ums-excluded': continue
        if uid.lower() in all_master_uids: continue
        master_counts[fak].add(uid)
        all_master_uids.add(uid.lower())
        synthetic_added.append({'UniID':uid,'Fakultas':fak,'person_type':ptype,'master_status':mstatus})
    (HIT_AUDIT_OUT/'synthetic_denominator_additions.json').write_text(
        json.dumps(synthetic_added,ensure_ascii=False,indent=2),encoding='utf-8')
    # Redistribusi fractionalValue dari non-ums-excluded ke anggota UMS lain di proyek yang sama
    non_ums_keys={
        'PERSON-'+hashlib.sha256(ov.get('UniID/synthetic ID','').strip().encode()).hexdigest()[:12].upper()
        for ov in override_rows_all if clean(ov.get('person_type',''))=='non-ums-excluded'
    }
    for project in projects:
        excl=[p for p in project['people'] if p['personKey'] in non_ums_keys]
        if not excl: continue
        eligible=[p for p in project['people'] if p['personKey'] not in non_ums_keys and p.get('matched')]
        if not eligible: continue
        for ex in excl:
            share=ex['fractionalValue']/len(eligible) if eligible else 0
            for ep in eligible: ep['fractionalValue']=round(ep['fractionalValue']+share,10)
            ex['fractionalValue']=0.0
            ex['participationEligible']=False
    tracker_by_faculty=defaultdict(set); hit_by_faculty=defaultdict(set)
    for project in projects:
        target=hit_by_faculty if project['program']=='HIT' else tracker_by_faculty
        for person in project['people']:
            if person.get('matched') and person.get('participationEligible',True) and person.get('faculty') in master_counts:
                target[person['faculty']].add(person['personKey'])
    participation_rows=summarize_faculty_participation(
        tracker_by_faculty,hit_by_faculty,{k:len(v) for k,v in master_counts.items()}
    )
    faculty_profiles=[]
    for r in participation_rows:
        old=old_profiles.get(r['faculty'],{})
        faculty_profiles.append({
            'faculty':r['faculty'],'allLecturers':r['totalMasterLecturers'],
            'uniqueInvolved':r['finalUnique'],'participationRate':r['newRate'],
            'medianFractional':f(old.get('median_fractional')),
            'trackerLecturers':r['trackerLecturers'],'hitLecturers':r['hitLecturers'],
            'overlapLecturers':r['overlap'],'newFromHit':r['newFromHit'],
            'oldParticipationRate':r['oldRate']
        })
    tracker_keys={key for values in tracker_by_faculty.values() for key in values}
    hit_keys={key for values in hit_by_faculty.values() for key in values}
    participation_summary={
        'trackerLecturers':len(tracker_keys),'hitLecturers':len(hit_keys),
        'overlapLecturers':len(tracker_keys & hit_keys),
        'newFromHit':len(hit_keys-tracker_keys),'finalUnique':len(tracker_keys|hit_keys)
    }
    with (HIT_AUDIT_OUT/'faculty_participation_before_after.csv').open('w',encoding='utf-8-sig',newline='') as fobj:
        fields=['faculty','trackerLecturers','hitLecturers','overlap','newFromHit','finalUnique','totalMasterLecturers','oldRate','newRate']
        writer=csv.DictWriter(fobj,fieldnames=fields);writer.writeheader();writer.writerows(participation_rows)
    (HIT_AUDIT_OUT/'participation_summary.json').write_text(json.dumps(participation_summary,ensure_ascii=False,indent=2),encoding='utf-8')
    metrics.update({
        'hit_verified_unique_lecturers':participation_summary['hitLecturers'],
        'hit_tracker_overlap_lecturers':participation_summary['overlapLecturers'],
        'hit_additional_unique_lecturers':participation_summary['newFromHit'],
        'final_unique_participating_lecturers':participation_summary['finalUnique'],
    })
    payload={'generatedAt':datetime.now().astimezone().isoformat(timespec='seconds'),'sourceRevisionMtime':datetime.fromtimestamp((REV/'PROJECT_LEVEL_DATA'/'project_level.csv').stat().st_mtime).astimezone().isoformat(timespec='seconds'),'annual':annual,'components':comps,'projects':projects,'facultyProfiles':faculty_profiles,'participationSummary':participation_summary,'qa':metrics,'groupingMethod':'ID proyek dibentuk konservatif dari tahun, unit pengelola, judul ternormalisasi, sheet sumber, dan baris sumber; baris hanya digabung bila seluruh kunci sama. Karena deduplikasi lintas sumber belum dibuktikan independen, jumlah ditulis sebagai proyek teridentifikasi.'}
    (OUT/'dashboard.json').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    metadata={'refreshDate':payload['generatedAt'],'sources':['Research Income _ Januari - Desember 24 dan 25.xlsx','Research_Income_Tracker_2024_2025.xlsx','data mybima.xlsx','Keluaran pipeline terintegrasi repository'],'baseline':annual,'coverage':{'matchedFraction':metrics['fraction_matched']-pending_master_value,'approvedPendingMaster':pending_master_value,'unallocatedFraction':metrics['fraction_unallocated'],'withoutInternalNames':metrics['projects_without_names_value']},'limitations':['Snapshot statis, bukan data waktu nyata.','DPPM dapat mencerminkan unit/program yang tercatat; pemberi dana akhir tidak disimpulkan tanpa verifikasi.','Pendanaan proyek dipetakan secara proporsional melalui personel internal; pendapatan laboratorium dan HIT dipetakan langsung melalui program studi/unit pemilik yang tercatat pada sumber.','Identitas berstatus APPROVED_PENDING_MASTER dapat masuk atribusi unit yang dikonfirmasi mentor, tetapi tidak dihitung sebagai UniID master atau participation rate.','Tahun HIT mengikuti tahun pada Tgl Ajuan, sama dengan Pivot Table 1 pada data mybima.xlsx.','Jumlah proyek adalah proyek teridentifikasi dengan pengelompokan konservatif, bukan klaim deduplikasi universal.']}
    (OUT/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"Terbangun: {len(comps)} komponen, {len(projects)} proyek teridentifikasi, {sum(len(p['people']) for p in projects)} relasi.")
if __name__=='__main__': main()
