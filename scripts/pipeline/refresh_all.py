#!/usr/bin/env python3
"""Jalankan pipeline Research Income dari input lokal menuju staging.

Tidak menimpa public/data. Promosi ke production dilakukan hanya setelah validasi.
"""
from __future__ import annotations
import argparse, os, shutil, subprocess, sys
from pathlib import Path

REPO=Path(__file__).resolve().parents[2]

def run(cmd, env):
    print('+', ' '.join(map(str,cmd)), flush=True)
    subprocess.run(cmd, cwd=REPO, env=env, check=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--input-dir', default=str(REPO/'data/raw'))
    ap.add_argument('--reference-dir', default=str(REPO/'data/reference'))
    ap.add_argument('--staging-dir', default=str(REPO/'data/processed'))
    ap.add_argument('--promote', action='store_true', help='Salin output tervalidasi ke public/data')
    args=ap.parse_args()
    inp=Path(args.input_dir).resolve(); ref=Path(args.reference_dir).resolve(); stage=Path(args.staging_dir).resolve()
    required=['Research_Income_Tracker_2024_2025.xlsx','pembersihan_data_dosen.xlsx','Master Data Author UMS.xlsx','data mybima.xlsx']
    missing=[name for name in required if not (inp/name).exists()]
    if missing:
        raise SystemExit('INPUT ERROR: file wajib tidak ditemukan di %s: %s' % (inp, ', '.join(missing)))
    override=ref/'approved_pending_master_overrides.json'
    if not override.exists():
        raise SystemExit('REFERENCE ERROR: approved_pending_master_overrides.json wajib tersedia di %s' % ref)
    phase3=stage/'phase3'; dashboard_stage=stage/'dashboard'
    if phase3.exists(): shutil.rmtree(phase3)
    if dashboard_stage.exists(): shutil.rmtree(dashboard_stage)
    env=os.environ.copy(); env.update({'PIPELINE_INPUT_DIR':str(inp),'PIPELINE_REFERENCE_DIR':str(ref),'PIPELINE_OUTPUT_DIR':str(phase3),'PIPELINE_PRODUCTION_DIR':str(dashboard_stage)})
    run([sys.executable,str(REPO/'scripts/validation/validate_inputs.py'),'--input-dir',str(inp)],env)
    run([sys.executable,str(REPO/'scripts/pipeline/phase3_revision.py')],env)
    run([sys.executable,str(REPO/'scripts/pipeline/build_dashboard_data.py')],env)
    dashboard=dashboard_stage/'dashboard.json'
    env['PIPELINE_DASHBOARD_JSON']=str(dashboard)
    run([sys.executable,str(REPO/'scripts/validation/validate_dashboard_data.py')],env)
    # EDA reads the committed snapshot by design; staging promotion is required first.
    if args.promote:
        production=REPO/'public/data'; production.mkdir(parents=True,exist_ok=True)
        for name in ['dashboard.json','metadata.json','hit_projects.json']:
            shutil.copy2(dashboard_stage/name,production/name)
        env['PIPELINE_DASHBOARD_JSON']=str(production/'dashboard.json')
        run([sys.executable,str(REPO/'scripts/eda/generate_deep_eda.py')],env)
        print('PROMOTED: staging output copied to public/data and EDA regenerated.')
    else:
        print('STAGING PASS: output remains in', dashboard_stage)
        print('Run again with --promote only after reviewing reconciliation.')

if __name__=='__main__': main()
