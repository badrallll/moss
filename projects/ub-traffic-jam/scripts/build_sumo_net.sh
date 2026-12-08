#!/usr/bin/env bash
# Build a SUMO network for Ulaanbaatar from the OSM download.
# Uses a local netconvert if installed, otherwise the official SUMO Docker image.
# Run scripts/fetch_ub_osm.py first.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=03-solution-simulation/output
IMAGE=ghcr.io/eclipse-sumo/sumo:latest
mkdir -p "$OUT"

if command -v netconvert >/dev/null 2>&1; then
  NETCONVERT=(netconvert)
else
  echo "netconvert not found locally; using Docker image $IMAGE"
  NETCONVERT=(docker run --rm -v "$PWD:/work" -w /work "$IMAGE" netconvert)
fi

"${NETCONVERT[@]}" --osm-files data/raw/ub.osm \
  --output-file "$OUT/ub.net.xml" \
  --geometry.remove --roundabouts.guess --ramps.guess \
  --junctions.join --tls.guess-signals --tls.discard-simple --tls.join \
  --tls.default-type actuated \
  --keep-edges.by-vclass passenger \
  --remove-edges.isolated --keep-edges.components 1 \
  --output.street-names \
  --log "$OUT/netconvert.log"

echo "Network: $OUT/ub.net.xml"
