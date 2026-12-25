#!/usr/bin/env python3
"""Append only missing bytes of the large package; verify the final remote size."""
from pathlib import Path
import time
from ftplib import FTP

local = Path('/home/ubuntu/meridian/dist/resources/downloads/meridian-legal-community-video-series.zip')
remote = 'semajhtims.com/meridian/resources/downloads/meridian-legal-community-video-series.zip'
username, password = Path('/tmp/.meridian-ns-credentials').read_text().splitlines()
size = local.stat().st_size

def get_remote_size():
    control = FTP('semajhtims.com', timeout=25)
    try:
        control.login(username, password)
        control.voidcmd('TYPE I')
        return control.size(remote)
    finally:
        try:
            control.quit()
        except Exception:
            control.close()

for attempt in range(30):
    offset = get_remote_size() or 0
    print(f'Attempt {attempt + 1}: remote offset {offset:,} / {size:,}', flush=True)
    if offset == size:
        print('Large package append completed and remotely size-verified.', flush=True)
        raise SystemExit(0)
    if offset > size:
        raise SystemExit(f'Refusing corrupt remote size: {offset} > {size}')
    control = FTP('semajhtims.com', timeout=45)
    try:
        control.login(username, password)
        control.voidcmd('TYPE I')
        with local.open('rb') as handle:
            handle.seek(offset)
            control.storbinary('APPE ' + remote, handle, blocksize=65536)
    except Exception as exc:
        print(type(exc).__name__ + '; checking how many bytes were committed', flush=True)
        time.sleep(2)
    finally:
        try:
            control.close()
        except Exception:
            pass
raise SystemExit('Large package could not be appended after 30 bounded attempts')
