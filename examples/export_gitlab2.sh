#!/usr/bin/env bash
# Build the fourth board set ("GitLab 2"): KiCad schematics from 42 public GitLab projects, pinned by commit,
# exported to netlists. See benchmarks/PROTOCOL_FALSE_ALARMS.md for how they were chosen. Needs git and
# kicad-cli 10 (set KICAD_CLI). Output: examples/gitlab2_netlists/
# The projects carry their own licenses, so neither schematics nor netlists are committed here.
set -euo pipefail
OUT=$(cd "$(dirname "$0")" && pwd)/gitlab2_netlists
SRC=${GITLAB2_SRC:-$(mktemp -d)}
KICAD_CLI=${KICAD_CLI:-kicad-cli}
mkdir -p "$OUT"
get() {  # project commit schematic name
  local d="$SRC/$4" dir
  dir=$(dirname "$3")
  if [ ! -d "$d" ]; then
    git init -q "$d"
    git -C "$d" remote add origin "https://gitlab.com/$1.git"
    git -C "$d" config remote.origin.promisor true
    git -C "$d" config remote.origin.partialclonefilter blob:none
    git -C "$d" fetch -q --depth 1 --filter=blob:none origin "$2"
    git -C "$d" checkout -q "$2" -- "${dir#./}/*.kicad_sch" "${dir#./}/*.kicad_pro"
  fi
  "$KICAD_CLI" sch export netlist -o "$d/out.net" "$d/$3" > /dev/null 2>&1
  cp "$d/out.net" "$OUT/$4.net" && echo "exported $4"
}
get BreadboardPIC/dspic30f4013 985570eb540042ed2d7959ef5b42abb56944af51 "dsPIC30F4013.kicad_sch" dspic30f4013
get CrisXed/dwc-5cm 7cbddad22bfac967098a22174350baa48c3a5751 "DelayLine5cm.kicad_sch" dwc_5cm
get OneGeekGuy/usbc_simplepd 0784a484ac807a31f34695f0920a9ce5131114bd "KiCAD/USBC_SimplePD.kicad_sch" usbc_simplepd
get ProtonFox/pf-gpsdo 60230f8a0002a974346d5d051965a1d1da3c9d7f "gpsdo-hardware/GPSDO.kicad_sch" pf_gpsdo
get RaithChr/lavarand-trng 6aedbbee0d6c53978d954f2d0f5e9aa13c63a5f7 "hardware/kicad/lavarand_trng.kicad_sch" lavarand_trng
get RaithChr/pic-programmer_pico2 3a3f00c19e0b8d47e81cd2f3569c11340b3674eb "kicad/PIC-Programmer_PICO2.kicad_sch" pic_programmer_pico2
get RolandWa/OpenFlexure_Microscope_expansion_board 4ee3db9a5511f41c8a3e17ed6cdca1510f311b0b "alt-sangaboard.kicad_sch" openflexure_microscope_expansion_board
get aairabella/kria-pci104e-carrier fe3d7e12014e6d93a03251a53bd247d0e6714830 "board/ambitious.kicad_sch" kria_pci104e_carrier
get afimpel-arduino/usb-port-tester ab7be9467a75845824ab72a2e7ef96d383891a0f "hardware/kicad/pro/usb-pt1-pro.kicad_sch" usb_port_tester
get alifilhan0/ch32v303cbt6-dev-board 0e93dcc3b205945928beda8c041f9d28d6d3b283 "ch32v303cbt6-evaluation.kicad_sch" ch32v303cbt6_dev_board
get allaepkf/obc-pcb aa04661b3be33904373371b32440fa9bdd68dbe4 "obc-adcs-board.kicad_sch" obc_pcb
get anphi/esp12-battery-breakout e667565107ab51903784c299f34bf749410638f6 "eda-simple-breakout/simple-breakout.kicad_sch" esp12_battery_breakout
get archadious1/kits/blastoff ea8e586c298935ec7b4d38761338ffd9eb93c0e1 "pcb/BlastOff.kicad_sch" blastoff
get atulravi/picuno 3a7e6273640cb40babcdc1761aa0a153e190c6d4 "v2/kicad/v2.0/rp2040-basic-m1.kicad_sch" picuno
get benbeezy/rp2040_NFC_login 50a96371ec4412c56efd2b2ca7e2dd8fb6f12b18 "KiCad/RP2040_minimal_v2.kicad_sch" rp2040_nfc_login
get bohlebots-sarcat/hardware/sarcat-main-pcb 789f303fb195e176468fd7ff25993a51010fe569 "sarcat-main-pcb.kicad_sch" sarcat_main_pcb
get bradanlane/explorerbadge_rp2040 e0478d2feccb4de4a165fed65a01bc6d33d4133d "hardware/project.kicad_sch" explorerbadge_rp2040
get brycedixon/PICOnsole a5ddc752b51b6b385938d893222ba0b6a3b4d7e2 "KiCad/PICOnsole/PICOnsole.kicad_sch" piconsole
get david-alvarez-rosa/FakeKeyboardMouse d3a2dacaa035f87893e38a03540c358adf7cc497 "hardware/rp2040-usb-a/fake_keyboard_mouse.kicad_sch" fakekeyboardmouse
get ece299-clock-radio/hardware 1437074aec61ae9202f9616e02412a6b4762333a "clock_radio.kicad_sch" ece299_clock_radio_hardware
get elmoutkool-group/catch-the-light/pcb 5245656e7e2ec36ecdcd0e8f0f3a58bfbf4ad46b "catchTheLight.kicad_sch" catch_the_light_pcb
get eo-personal/can-daq 772d8e7e9be3311edaffb36c66a9dfd121732656 "can-daq-pcb/can-daq-pcb.kicad_sch" can_daq
get femtofant/sensor-board-pcb 4010dbe2dd0ab83de11d326dd1020bc29a51e2ee "micromouse sensor board.kicad_sch" sensor_board_pcb
get inventoteca/esp32_motherboard 02240f09e812c6857fb161698c26f2bd73b70ea8 "esp32_motherboard.kicad_sch" esp32_motherboard
get jasuramme/imx6-openrex-kicad-port cf7d5f9a2f670dcaefaa69f01646b19bf9e014e3 "rex.kicad_sch" imx6_openrex_kicad_port
get jmadden173/keyboard-hardware 435e0fd5bf3e213fdcdd609e153357a6b4a31990 "keyboard/keyboard.kicad_sch" keyboard_hardware
get librerouter/boards 6a7d6fac739f618adf185442d2d5b5b36f01d4f3 "designs/LR2/mega_board/mega_board.kicad_sch" librerouter_boards
get mark-giebler/PCBA_System_I_A_rebuild_card1 00e05a3735ad150f80df47ecca3af8b6f2f471f4 "System_I_A_rebuild_card1.kicad_sch" pcba_system_i_a_rebuild_card1
get ohmpi/ohmpi ae4d12dd314051ead9d7c9646929ae29f7756078 "PCB_boards/mux_boards/mux.2024.0.0/mux.2024.0.0.kicad_sch" ohmpi
get olliver/MHI-AC-Ctrl_PCB 279eb1342a50ad29fb3ef445fa191763b3b42fef "MHI-AC-CTRL.kicad_sch" mhi_ac_ctrl_pcb
get parkview/Simple-Add-On_Tester_PCBs ba55cb68806e5411de7d40d935433ce568eaa960 "PCB/RP2040_SAO_Controller/Version_1.1-KiCAD_Workshop/RP2040_minimal_r2.kicad_sch" simple_add_on_tester_pcbs
get path9234/esp-aquarium-controller-hardware 300d30a2f23d65780490134bbc32bba84f9841b4 "ESParium/ESParium.kicad_sch" esp_aquarium_controller_hardware
get sanoojes/NoodleBoard b5628ff7cabb2a7a09452c28dc0b95ae5ecc4909 "NoodleBoard.kicad_sch" noodleboard
get sat-polsl/cubesat/eps/eps-pcb d9ddc467d06002637d86aad3e3bc086818e59ec4 "EPS.kicad_sch" eps_pcb
get sixxie/dragon64 36425078b2b64878e3003b8119d48a38e90f89cd "dragon64.kicad_sch" dragon64
get skn_MOS/piwo_rx_rp2040 dbbd8b909777db22c016f45a373261f9dd86bac8 "PiwoRX.kicad_sch" piwo_rx_rp2040
get smt-pnp-machine/pcb/rs485-feeder a8c8451430299ea4c8f230ae924a9cbc58acdb9b "Feeder_PCB_RS485.kicad_sch" rs485_feeder
get stavros/sensor-board a2562fede3fafa14b8e0460754b8618ef68bf5a1 "pcb/sensor_board.kicad_sch" sensor_board
get stefanrucki/flight-controller 498e7c9121aaae093c5f07dd0536163e6c5af2ed "flight-controller.kicad_sch" flight_controller
get uem-tfm/dragino-lgt92-fork-kicad-hardware 98c84f069c02d2560da6c5f172256990db245902 "Rev-1.5.1/LGT-92_v1.5.1-TFM.kicad_sch" dragino_lgt92_fork_kicad_hardware
get usbsid-pico/USBSID-Pico 0aedddf4a0de6fc5060772c1e3a062b93b1f4e60 "hardware/USBSID-Pico-v1.0/USBSID-Pico-v1.0.kicad_sch" usbsid_pico
get zubeyird/arm-m0-wireless-sensor-and-development-board 740c65df89bc95963ab261341e596f627ff856f8 "hardware/generic_mspm0_pcb.kicad_sch" arm_m0_wireless_sensor_and_development_board
