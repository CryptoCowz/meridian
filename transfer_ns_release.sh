#!/usr/bin/env bash
set -euo pipefail
script=/tmp/.meridian-lftp-commands
source_dir="${MERIDIAN_TRANSFER_SOURCE:-/home/ubuntu/meridian/dist}"
MERIDIAN_TRANSFER_SOURCE="$source_dir" python3 - <<'PY'
from pathlib import Path
import os
u,p=Path('/tmp/.meridian-ns-credentials').read_text().splitlines()
Path('/tmp/.meridian-lftp-commands').write_text(f'''set cmd:fail-exit yes
set ftp:ssl-allow no
set ftp:passive-mode true
set ftp:prefer-epsv off
set net:max-retries 12
set net:timeout 35
set net:reconnect-interval-base 8
set net:reconnect-interval-max 30
set net:reconnect-interval-multiplier 1
set xfer:clobber on
set ftp:charset UTF-8
open ftp://semajhtims.com
user {u} {p}
cd semajhtims.com/meridian
mirror --reverse --continue --parallel=1 --use-pget-n=1 --no-perms --verbose=1 {os.environ['MERIDIAN_TRANSFER_SOURCE']} .
bye
''');Path('/tmp/.meridian-lftp-commands').chmod(0o600)
PY
trap 'rm -f "$script"' EXIT
lftp -f "$script"
