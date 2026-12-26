#!/bin/bash
# paint.sh [view ...] : paints the background views into $PLATES, 4 at a time (about 10-12 min for all seven)
. "$(dirname "$0")/env.sh"; mkdir -p "$PLATES"; [ $# -gt 0 ] || set -- g_meadow g_coast g_edge g_low g_cove g_sea g_track
[ -f "$PLATES/h_plates.json" ] || echo '{}' > "$PLATES/h_plates.json"
for v in "$@"; do py plates.py $v & done; wait
