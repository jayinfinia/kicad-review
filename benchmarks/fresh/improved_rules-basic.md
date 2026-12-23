## Results: mode=rules-basic, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 12 | 12 | 100% | 0 |
| float_input | 12 | 12 | 100% | 0 |
| float_power_pin | 12 | 12 | 100% | 0 |
| supply_to_ground | 12 | 12 | 100% | 0 |
| rail_typo | 12 | 12 | 100% | 0 |
| remove_pullup | 12 | 5 | 42% | 0 |
| pullup_to_ground | 12 | 5 | 42% | 0 |
| pullup_wrong_rail | 12 | 0 | 0% | 0 |
| cap_undervoltage | 12 | 12 | 100% | 0 |
| short_led_resistor | 12 | 0 | 0% | 0 |
| remove_crystal_caps | 3 | 1 | 33% | 0 |
| **all** | **123** | **83** | **67%** | **0** |

Precision of new findings (point at the seeded bug): 100% (101 of 101)

Findings on the unmodified designs (not scored; may be real issues or false positives): cm5_minima 10, jetson_agx_thor_baseboard 25, multichannel_mixer 0, openair_max 2, royalblue54l_feather 1, tinytapeout_demo 0, vme_wren 15

Recall 83/123, 95% Wilson interval 59% to 75%. Strict recall (the finding also has the bug's category) 81/123, 57% to 74%.
Warnings and errors on the unmodified designs: 53 in total.
