#!/bin/bash
# Full rebuild. Needs the SolidCraft CLI in _tools/ and CableCauldron 0.35.0 unpacked in _plugins/installed/ (neither is in git).
set -e; cd "$(dirname "$0")/.."; PY=${PY:-/workspace/.venv-cad/bin/python}
[ -n "$SKIP_PARTS" ] || $PY cad/build_parts.py
$PY cad/harness.py 1300
$PY cad/build_harness.py
$PY cad/build_final.py
$PY analysis/hydrostatics.py
$PY cad/check.py cad/rc_submarine_assembly.sc _work/intf_full.json
$PY analysis/interference.py
