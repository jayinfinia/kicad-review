## Results: mode=rules, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 12 | 12 | 100% | 0 |
| float_input | 12 | 12 | 100% | 0 |
| float_power_pin | 12 | 12 | 100% | 0 |
| supply_to_ground | 12 | 12 | 100% | 0 |
| rail_typo | 12 | 12 | 100% | 0 |
| remove_pullup | 12 | 5 | 42% | 0 |
| pullup_to_ground | 12 | 7 | 58% | 0 |
| pullup_wrong_rail | 12 | 6 | 50% | 0 |
| cap_undervoltage | 12 | 12 | 100% | 0 |
| short_led_resistor | 12 | 10 | 83% | 0 |
| remove_crystal_caps | 3 | 3 | 100% | 0 |
| **all** | **123** | **103** | **84%** | **0** |

Precision of new findings (point at the seeded bug): 100% (125 of 125)

Findings on the unmodified designs (not scored; may be real issues or false positives): cm5_minima 16, jetson_agx_thor_baseboard 47, multichannel_mixer 0, openair_max 3, royalblue54l_feather 10, tinytapeout_demo 1, vme_wren 16

Recall 103/123, 95% Wilson interval 76% to 89%. Strict recall (the finding also has the bug's category) 102/123, 75% to 89%.
Warnings and errors on the unmodified designs: 93 in total.
