## Results: mode=rules, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 12 | 12 | 100% | 0 |
| float_input | 12 | 12 | 100% | 0 |
| float_power_pin | 12 | 12 | 100% | 0 |
| supply_to_ground | 12 | 12 | 100% | 0 |
| rail_typo | 12 | 12 | 100% | 0 |
| remove_pullup | 12 | 5 | 42% | 0 |
| pullup_to_ground | 12 | 10 | 83% | 0 |
| pullup_wrong_rail | 12 | 8 | 67% | 0 |
| cap_undervoltage | 12 | 12 | 100% | 0 |
| short_led_resistor | 12 | 12 | 100% | 0 |
| remove_crystal_caps | 3 | 3 | 100% | 0 |
| **all** | **123** | **110** | **89%** | **0** |

Precision of new findings (point at the seeded bug): 100% (136 of 136)

Findings on the unmodified designs (not scored; may be real issues or false positives): cm5_minima 9, jetson_agx_thor_baseboard 48, multichannel_mixer 0, openair_max 1, royalblue54l_feather 7, tinytapeout_demo 1, vme_wren 11

Recall 110/123, 95% Wilson interval 83% to 94%. Strict recall (the finding also has the bug's category) 108/123, 81% to 92%.
Warnings and errors on the unmodified designs: 77 in total.
