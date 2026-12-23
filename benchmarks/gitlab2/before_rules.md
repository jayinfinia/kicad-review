## Results: mode=rules, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 24 | 24 | 100% | 0 |
| float_input | 24 | 24 | 100% | 0 |
| float_power_pin | 24 | 24 | 100% | 0 |
| supply_to_ground | 24 | 24 | 100% | 0 |
| rail_typo | 24 | 24 | 100% | 0 |
| remove_pullup | 24 | 14 | 58% | 0 |
| pullup_to_ground | 24 | 14 | 58% | 0 |
| pullup_wrong_rail | 24 | 19 | 79% | 2 |
| cap_undervoltage | 24 | 24 | 100% | 0 |
| short_led_resistor | 24 | 24 | 100% | 0 |
| remove_crystal_caps | 22 | 22 | 100% | 1 |
| **all** | **262** | **237** | **90%** | **3** |

Precision of new findings (point at the seeded bug): 99% (298 of 301)

Findings on the unmodified designs (not scored; may be real issues or false positives): arm_m0_wireless_sensor_and_development_board 10, blastoff 1, can_daq 3, catch_the_light_pcb 1, ch32v303cbt6_dev_board 0, dragino_lgt92_fork_kicad_hardware 5, dragon64 8, dspic30f4013 3, dwc_5cm 0, ece299_clock_radio_hardware 8, eps_pcb 44, esp12_battery_breakout 4, esp32_motherboard 11, esp_aquarium_controller_hardware 7, explorerbadge_rp2040 4, fakekeyboardmouse 1, flight_controller 2, imx6_openrex_kicad_port 2, keyboard_hardware 2, kria_pci104e_carrier 12, lavarand_trng 1, librerouter_boards 2, mhi_ac_ctrl_pcb 5, noodleboard 1, obc_pcb 10, ohmpi 6, openflexure_microscope_expansion_board 20, pcba_system_i_a_rebuild_card1 29, pf_gpsdo 7, pic_programmer_pico2 7, piconsole 11, picuno 0, piwo_rx_rp2040 7, rp2040_nfc_login 2, rs485_feeder 1, sarcat_main_pcb 5, sensor_board 2, sensor_board_pcb 3, simple_add_on_tester_pcbs 1, usb_port_tester 0, usbc_simplepd 0, usbsid_pico 6

Recall 237/262, 95% Wilson interval 86% to 93%. Strict recall (the finding also has the bug's category) 230/262, 83% to 91%.
Warnings and errors on the unmodified designs: 254 in total.
