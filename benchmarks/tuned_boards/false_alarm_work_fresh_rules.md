## Results: mode=rules, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 12 | 12 | 100% | 0 |
| float_input | 12 | 12 | 100% | 0 |
| float_power_pin | 12 | 12 | 100% | 0 |
| supply_to_ground | 12 | 12 | 100% | 0 |
| rail_typo | 12 | 12 | 100% | 0 |
| remove_pullup | 12 | 5 | 42% | 0 |
| pullup_to_ground | 12 | 9 | 75% | 0 |
| pullup_wrong_rail | 12 | 8 | 67% | 0 |
| cap_undervoltage | 12 | 12 | 100% | 0 |
| short_led_resistor | 12 | 12 | 100% | 0 |
| remove_crystal_caps | 3 | 3 | 100% | 0 |
| **all** | **123** | **109** | **89%** | **0** |

Precision of new findings (point at the seeded bug): 100% (134 of 134)

Findings on the unmodified designs (not scored; may be real issues or false positives): cm5_minima 9, jetson_agx_thor_baseboard 46, multichannel_mixer 0, openair_max 1, royalblue54l_feather 7, tinytapeout_demo 0, vme_wren 10

Recall 109/123, 95% Wilson interval 82% to 93%. Strict recall (the finding also has the bug's category) 107/123, 80% to 92%.
Warnings and errors on the unmodified designs: 73 in total.
