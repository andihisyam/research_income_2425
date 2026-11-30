#!/usr/bin/env python3
"""Kompatibilitas lama untuk validator dashboard terintegrasi."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/'validation'/'validate_dashboard_data.py'), run_name='__main__')
