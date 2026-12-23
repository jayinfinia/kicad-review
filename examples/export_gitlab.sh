#!/usr/bin/env bash
# Build the third board set ("GitLab"): netlists committed in fifteen public GitLab projects, pinned by commit.
# See benchmarks/PROTOCOL_PULLUPS.md for how they were chosen. Needs only git. Output: examples/gitlab_netlists/
# The projects carry their own licenses, so the netlists are not committed here.
set -euo pipefail
OUT=$(cd "$(dirname "$0")" && pwd)/gitlab_netlists
SRC=${GITLAB_SRC:-$(mktemp -d)}
mkdir -p "$OUT"
get() {  # project commit path name
  local d="$SRC/$4"
  if [ ! -d "$d" ]; then
    git init -q "$d"
    git -C "$d" remote add origin "https://gitlab.com/$1.git"
    git -C "$d" config remote.origin.promisor true
    git -C "$d" config remote.origin.partialclonefilter blob:none
    git -C "$d" fetch -q --depth 1 --filter=blob:none origin "$2"
  fi
  git -C "$d" show "$2:$3" > "$OUT/$4.net" && echo "fetched $4"
}
get hardware993532/rp2040_dev_kit 9646a7d40e5c6c75860db8555ae22a94cc747fe8 "pcb/rp2040_dev.net" rp2040_dev
get motivemachine/aprs-mini-repeater d8b34e6f51bf7d19013a95fd9961f8aa8a0ae9ce "hardware/v1.0/APRS_MicroNode.net" aprs_micronode
get LukasBraendli/diy_f7-flightcontroller b45d8957d1969fb44e896f6f763b9d09f3363393 "Flightcontroller_2.net" f7_flightcontroller
get anatal/JP8-4-ALL da1b8141dd02e2997f5255e9f0aed4e7fcef8d65 "JP8-voice.net" jp8_voice
get motivemachine/lora-motion-sensor 4a9eec78f09d667ed9baad22b11b49fed47471c0 "hardware/LORA_motionsensor.net" lora_motion_sensor
get apollo-lhc/hardware/apollosm-hw 9d6bc70964ba70f96fab3378a9b5d6b57228d5d3 "carrier.net" carrier
get ballarat-hackerspace/projects/pixie a36c02e13875c98b8b28e3ee4911f7c87b187bda "hardware/pixie.net" pixie
get fantomsam/morfeas_project 39dddbba2945bdc2c92c655358d7bff1aa28576c "src/Morfeas_RPi_Hat/Hardware/Morfeas_Rpi_Hat.net" morfeas_rpi_hat
get our-sci/manufacturing/reflectance-spec-PCB 05f8d778baf8cb1e5b962547441dec95f8f1ef8d "main/main.net" multispeq_main
get armannd092/plango_electronics a619eba91f2b56068803d605da64e40691dc3d0e "PlanGoV1.0/PlanGoNet0.0.net" plango
get motivemachine/dual-swing-gate-controller 97ca75196665e31d61496812da173265826ac8b2 "hardware/DrivewayGateControl.net" driveway_gate
get MarinJohannes/pcbiere c0634b011180d6401853ae73abc04b2cf91da725 "Hardware/biere.net" biere
get gio.amp/power-electronics-embedded-project 8567639b45e0464691265e3ed2aaed4159eade6d "PowerElectronicsII.net" power_electronics_ii
get Akshay_chandran/ulp-lora_v1.4-pcb 9a13ec950103398a5b5eb8ed971bb735662264b0 "Design files/ULP Lora.net" ulp_lora
get dorukerel3/CYD_Marauder 50d9ef8985f36c85b2820a35935fc02fdfc2d12d "CYD_Marauder_Firmware/libs/PicoDVI_-_Adafruit_Fork/hardware/board/picodvi.net" picodvi
