## Results: mode=rules, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 24 | 24 | 100% | 0 |
| float_input | 24 | 23 | 96% | 1 |
| float_power_pin | 24 | 24 | 100% | 0 |
| supply_to_ground | 24 | 24 | 100% | 0 |
| rail_typo | 24 | 24 | 100% | 0 |
| remove_pullup | 24 | 9 | 38% | 0 |
| pullup_to_ground | 24 | 13 | 54% | 0 |
| pullup_wrong_rail | 24 | 11 | 46% | 1 |
| cap_undervoltage | 24 | 24 | 100% | 0 |
| short_led_resistor | 15 | 15 | 100% | 0 |
| remove_crystal_caps | 7 | 7 | 100% | 0 |
| **all** | **238** | **198** | **83%** | **2** |

Precision of new findings (point at the seeded bug): 99% (259 of 261)

Findings on the unmodified designs (not scored; may be real issues or false positives): aprs_micronode 4, biere 1, carrier 4, driveway_gate 5, f7_flightcontroller 1, jp8_voice 17, lora_motion_sensor 0, morfeas_rpi_hat 1, multispeq_main 1, picodvi 0, pixie 1, plango 9, power_electronics_ii 0, rp2040_dev 5, ulp_lora 1

Recall 198/238, 95% Wilson interval 78% to 87%. Strict recall (the finding also has the bug's category) 191/238, 75% to 85%.
Warnings and errors on the unmodified designs: 50 in total.
