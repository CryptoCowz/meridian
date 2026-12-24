#!/usr/bin/env python3
"""Regenerate the included synthetic corpus (optional ReportLab/Pillow required)."""
import json
from harness.fixtures import generate

if __name__ == '__main__':
    manifest=generate()
    print(json.dumps({k:manifest[k] for k in ['documents','versions','unique_documents','formats','synthetic','live_connected']},indent=2))
