#!/usr/bin/env bash
# Build the second held-out ("fresh") set: seven real boards that ship as KiCad 10 demo projects, pinned to
# one commit of the KiCad repository. None of them was used while the rules were written (see
# benchmarks/PROTOCOL.md). Needs git and KiCad 10 (kicad-cli). Output: examples/fresh_netlists/*.net
# The projects carry their own licenses, so the netlists are not committed here.
#   KICAD_CLI  kicad-cli binary to use (default: kicad-cli)
#   FRESH_SRC  scratch directory for the sources and exported files (default: a temp dir)
set -euo pipefail
COMMIT=3cc3d4acae747c688b100d65ca68dd4b28bb80d6
CLI=${KICAD_CLI:-kicad-cli}
OUT=$(cd "$(dirname "$0")" && pwd)/fresh_netlists
SRC=${FRESH_SRC:-$(mktemp -d)}
mkdir -p "$OUT" "$SRC"
if [ ! -d "$SRC/kicad/.git" ]; then
  git init -q "$SRC/kicad"
  git -C "$SRC/kicad" remote add origin https://gitlab.com/kicad/code/kicad.git
  git -C "$SRC/kicad" config extensions.partialClone origin
  git -C "$SRC/kicad" sparse-checkout set demos
  git -C "$SRC/kicad" fetch -q --depth 1 --filter=blob:none origin "$COMMIT"
fi
git -C "$SRC/kicad" checkout -q "$COMMIT"
sch() {  # path-under-demos output-name
  "$CLI" sch export netlist -o "$SRC/$2.net" "$SRC/kicad/demos/$1" >/dev/null
  cp "$SRC/$2.net" "$OUT/$2.net" && echo "exported $2"
}
sch cm5_minima/CM5_MINIMA_3.kicad_sch cm5_minima
sch jetson-agx-thor-baseboard/jetson-agx-thor-baseboard.kicad_sch jetson_agx_thor_baseboard
sch multichannel/multichannel_mixer.kicad_sch multichannel_mixer
sch openair-max/One-Air-Max.kicad_sch openair_max
sch royalblue54L_feather/RoyalBlue54L-Feather.kicad_sch royalblue54l_feather
sch tiny_tapeout/tinytapeout-demo.kicad_sch tinytapeout_demo
sch vme-wren/vme-wren.kicad_sch vme_wren
