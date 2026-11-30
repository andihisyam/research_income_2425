#!/usr/bin/env python3
"""Kompatibilitas lama: gunakan scripts/pipeline/refresh_all.py.

Perintah ini sengaja tidak menjalankan build parsial dari folder eksternal.
"""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/'pipeline'/'refresh_all.py'), run_name='__main__')
