## Results: mode=rules-basic, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 24 | 24 | 100% | 0 |
| float_input | 24 | 24 | 100% | 0 |
| float_power_pin | 24 | 24 | 100% | 0 |
| supply_to_ground | 24 | 24 | 100% | 0 |
| rail_typo | 24 | 24 | 100% | 0 |
| remove_pullup | 24 | 13 | 54% | 0 |
| pullup_to_ground | 24 | 3 | 12% | 0 |
| pullup_wrong_rail | 24 | 0 | 0% | 0 |
| cap_undervoltage | 24 | 24 | 100% | 0 |
| short_led_resistor | 24 | 0 | 0% | 0 |
| remove_crystal_caps | 22 | 0 | 0% | 1 |
| **all** | **262** | **160** | **61%** | **1** |

Precision of new findings (point at the seeded bug): 100% (204 of 205)

Findings on the unmodified designs (not scored; may be real issues or false positives): arm_m0_wireless_sensor_and_development_board 7, blastoff 0, can_daq 1, catch_the_light_pcb 0, ch32v303cbt6_dev_board 0, dragino_lgt92_fork_kicad_hardware 1, dragon64 4, dspic30f4013 1, dwc_5cm 0, ece299_clock_radio_hardware 5, eps_pcb 38, esp12_battery_breakout 3, esp32_motherboard 4, esp_aquarium_controller_hardware 3, explorerbadge_rp2040 0, fakekeyboardmouse 0, flight_controller 2, imx6_openrex_kicad_port 1, keyboard_hardware 0, kria_pci104e_carrier 10, lavarand_trng 0, librerouter_boards 3, mhi_ac_ctrl_pcb 5, noodleboard 0, obc_pcb 6, ohmpi 2, openflexure_microscope_expansion_board 18, pcba_system_i_a_rebuild_card1 9, pf_gpsdo 4, pic_programmer_pico2 4, piconsole 9, picuno 0, piwo_rx_rp2040 6, rp2040_nfc_login 0, rs485_feeder 0, sarcat_main_pcb 2, sensor_board 0, sensor_board_pcb 2, simple_add_on_tester_pcbs 1, usb_port_tester 0, usbc_simplepd 2, usbsid_pico 5

Recall 160/262, 95% Wilson interval 55% to 67%. Strict recall (the finding also has the bug's category) 154/262, 53% to 65%.
Warnings and errors on the unmodified designs: 158 in total.
