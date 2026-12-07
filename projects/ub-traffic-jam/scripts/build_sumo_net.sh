#!/usr/bin/env bash
# Build a SUMO network for Ulaanbaatar from the OSM download.
# Needs SUMO installed (netconvert on PATH). Run fetch_ub_osm.py first.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=03-solution-simulation/output
mkdir -p "$OUT"
netconvert --osm-files data/raw/ub.osm \
  --output-file "$OUT/ub.net.xml" \
  --geometry.remove --roundabouts.guess --ramps.guess \
  --junctions.join --tls.guess-signals --tls.discard-simple --tls.join \
  --tls.default-type actuated \
  --keep-edges.by-vclass passenger
echo "Network: $OUT/ub.net.xml  (open with: sumo-gui -n $OUT/ub.net.xml)"
