#!/usr/bin/env python3
from __future__ import annotations
import argparse, shutil, tempfile
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--staging-dir',required=True); ap.add_argument('--production-dir',required=True); args=ap.parse_args()
    staging=Path(args.staging_dir); production=Path(args.production_dir)
    names=['dashboard.json','metadata.json','hit_projects.json']
    missing=[n for n in names if not (staging/n).exists()]
    if missing: raise SystemExit('PROMOTION ERROR: staging snapshot tidak lengkap: '+', '.join(missing))
    production.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='research-income-promote-',dir=production.parent) as tmp:
        tmp=Path(tmp)
        for n in names: shutil.copy2(staging/n,tmp/n)
        backup=tmp/'backup'; backup.mkdir()
        existing={n:(production/n).exists() for n in names}
        for n in names:
            if existing[n]: shutil.copy2(production/n,backup/n)
        try:
            for n in names: shutil.copy2(tmp/n,production/n)
        except Exception:
            for n in names:
                if existing[n]: shutil.copy2(backup/n,production/n)
                elif (production/n).exists(): (production/n).unlink()
            raise
    print('PROMOTION PASS: exact validated staging snapshot promoted with rollback protection.')
if __name__=='__main__': main()
