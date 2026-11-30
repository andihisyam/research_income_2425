#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
from openpyxl import load_workbook

def rows(path,sheet):
    wb=load_workbook(path,read_only=True,data_only=True); ws=wb[sheet]
    it=ws.iter_rows(values_only=True); headers=[str(x).strip() if x is not None else '' for x in next(it)]
    return [dict(zip(headers,row)) for row in it if row and row[0] is not None]
def norm(v): return ' '.join(str(v or '').split()).strip()
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input-dir',required=True); ap.add_argument('--output',required=True); args=ap.parse_args()
    root=Path(args.input_dir); clean=rows(root/'pembersihan_data_dosen.xlsx','Dosen_Unik_822'); master=rows(root/'Master Data Author UMS.xlsx','Master Data Author UMS')
    official={norm(x.get('UniID')):x for x in master if norm(x.get('UniID'))}; cleaned={norm(x.get('UniID')):x for x in clean if norm(x.get('UniID'))}
    missing_in_master=sorted(set(cleaned)-set(official)); master_only=sorted(set(official)-set(cleaned)); differences=[]
    for uid in sorted(set(cleaned)&set(official)):
        fields=[f for f in ['Nama dengan gelar','Fakultas','Prodi'] if norm(cleaned[uid].get(f))!=norm(official[uid].get(f))]
        if fields: differences.append({'UniID':uid,'fields':fields})
    result={'cleanedRows':len(clean),'officialRows':len(master),'cleanedUniqueUniID':len(cleaned),'officialUniqueUniID':len(official),'missingInOfficialMaster':missing_in_master,'masterOnly':master_only,'fieldDifferences':differences,'status':'PASS' if not missing_in_master and not differences else 'REVIEW'}
    Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'cleanedRows':len(clean),'officialRows':len(master),'missingInOfficialMaster':len(missing_in_master),'masterOnly':len(master_only),'fieldDifferences':len(differences)},ensure_ascii=False))
    if differences or missing_in_master: raise SystemExit(2)
if __name__=='__main__': main()
