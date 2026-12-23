## Results: mode=rules-basic, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 24 | 24 | 100% | 0 |
| float_input | 24 | 24 | 100% | 1 |
| float_power_pin | 24 | 24 | 100% | 0 |
| supply_to_ground | 24 | 24 | 100% | 0 |
| rail_typo | 24 | 24 | 100% | 0 |
| remove_pullup | 24 | 7 | 29% | 0 |
| pullup_to_ground | 24 | 2 | 8% | 0 |
| pullup_wrong_rail | 24 | 0 | 0% | 0 |
| cap_undervoltage | 24 | 24 | 100% | 0 |
| short_led_resistor | 15 | 0 | 0% | 0 |
| remove_crystal_caps | 7 | 0 | 0% | 0 |
| **all** | **238** | **153** | **64%** | **1** |

Precision of new findings (point at the seeded bug): 99% (198 of 199)

Findings on the unmodified designs (not scored; may be real issues or false positives): aprs_micronode 6, biere 2, carrier 67, driveway_gate 8, f7_flightcontroller 0, jp8_voice 23, lora_motion_sensor 0, morfeas_rpi_hat 1, multispeq_main 5, picodvi 0, pixie 4, plango 9, power_electronics_ii 3, rp2040_dev 1, ulp_lora 0

Recall 153/238, 95% Wilson interval 58% to 70%. Strict recall (the finding also has the bug's category) 151/238, 57% to 69%.
Warnings and errors on the unmodified designs: 129 in total.
