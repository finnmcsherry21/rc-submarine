#!/bin/bash
# Full rebuild. Needs the SolidCraft CLI in _tools/ and CableCauldron 0.35.0 unpacked in _plugins/installed/ (neither is in git).
set -e; cd "$(dirname "$0")/.."; PY=${PY:-/workspace/.venv-cad/bin/python}
[ -n "$SKIP_PARTS" ] || $PY cad/build_parts.py
$PY cad/harness.py 1300
$PY cad/route_vertical_cables.py save
$PY cad/build_harness.py
$PY cad/build_final.py
$PY analysis/hydrostatics.py
$PY analysis/engineering_analysis.py
mkdir -p _work/rend
$PY renders/scripts/export_meshes.py
$PY analysis/mesh_interference.py
$PY renders/scripts/render_all.py ortho
$PY renders/scripts/annotate.py iso inside rear exploded plates
