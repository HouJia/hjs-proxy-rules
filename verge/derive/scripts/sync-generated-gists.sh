#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/../../.."
python3 tools/public.py test
python3 tools/public.py index
exec python3 -B tools/publish_pair.py "$@"
