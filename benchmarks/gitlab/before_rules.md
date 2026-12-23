## Results: mode=rules, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 24 | 24 | 100% | 0 |
| float_input | 24 | 24 | 100% | 1 |
| float_power_pin | 24 | 24 | 100% | 0 |
| supply_to_ground | 24 | 24 | 100% | 0 |
| rail_typo | 24 | 24 | 100% | 0 |
| remove_pullup | 24 | 9 | 38% | 0 |
| pullup_to_ground | 24 | 11 | 46% | 0 |
| pullup_wrong_rail | 24 | 7 | 29% | 0 |
| cap_undervoltage | 24 | 24 | 100% | 0 |
| short_led_resistor | 15 | 11 | 73% | 0 |
| remove_crystal_caps | 7 | 7 | 100% | 0 |
| **all** | **238** | **189** | **79%** | **1** |

Precision of new findings (point at the seeded bug): 100% (249 of 250)

Findings on the unmodified designs (not scored; may be real issues or false positives): aprs_micronode 12, biere 4, carrier 78, driveway_gate 28, f7_flightcontroller 1, jp8_voice 23, lora_motion_sensor 1, morfeas_rpi_hat 3, multispeq_main 20, picodvi 1, pixie 4, plango 11, power_electronics_ii 5, rp2040_dev 5, ulp_lora 1

Recall 189/238, 95% Wilson interval 74% to 84%. Strict recall (the finding also has the bug's category) 186/238, 72% to 83%.
Warnings and errors on the unmodified designs: 197 in total.
