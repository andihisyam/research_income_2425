#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path
from openpyxl import load_workbook

REQUIRED={
 'Research_Income_Tracker_2024_2025.xlsx': {'sheet':'Research Income Tracker','columns':['Tahun','Jumlah Dana (IDR)','Masuk Aggregated?','Unit Pengelola','Skema Pendanaan']},
 'pembersihan_data_dosen.xlsx': {'sheet':'Dosen_Unik_822','columns':['UniID','Nama dengan gelar','Fakultas','Prodi']},
 'Master Data Author UMS.xlsx': {'sheet':'Master Data Author UMS','columns':['UniID','Nama dengan gelar','Fakultas','Prodi']},
 'data mybima.xlsx': {'sheet':'1_Ajuan','columns':['ID','Tgl Ajuan','Status','Dana Disetujui','Fakultas','Prodi']},
}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input-dir',required=True); args=ap.parse_args(); root=Path(args.input_dir)
    errors=[]
    for filename,spec in REQUIRED.items():
        path=root/filename
        if not path.exists(): errors.append(f'{filename}: file tidak ditemukan') ; continue
        try:
            wb=load_workbook(path,read_only=True,data_only=True)
            if spec['sheet'] not in wb.sheetnames: errors.append(f'{filename}: sheet {spec["sheet"]!r} tidak ditemukan'); continue
            ws=wb[spec['sheet']]; it=ws.iter_rows(values_only=True); headers=set(str(x).strip() for x in next(it))
            missing=[c for c in spec['columns'] if c not in headers]
            if missing: errors.append(f'{filename}: kolom wajib hilang: {", ".join(missing)}')
        except Exception as exc: errors.append(f'{filename}: gagal dibaca: {exc}')
    if errors: raise SystemExit('SOURCE VALIDATION ERROR:\n- '+'\n- '.join(errors))
    print('SOURCE VALIDATION PASS: seluruh workbook, sheet, dan kolom wajib tersedia.')
if __name__=='__main__': main()
