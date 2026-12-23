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

Precision of new findings (point at the seeded bug): 99% (267 of 269)

Findings on the unmodified designs (not scored; may be real issues or false positives): aprs_micronode 10, biere 4, carrier 74, driveway_gate 25, f7_flightcontroller 1, jp8_voice 23, lora_motion_sensor 1, morfeas_rpi_hat 3, multispeq_main 16, picodvi 1, pixie 4, plango 12, power_electronics_ii 3, rp2040_dev 7, ulp_lora 1

Recall 198/238, 95% Wilson interval 78% to 87%. Strict recall (the finding also has the bug's category) 195/238, 77% to 86%.
Warnings and errors on the unmodified designs: 185 in total.
