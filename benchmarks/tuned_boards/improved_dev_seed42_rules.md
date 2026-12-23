## Results: mode=rules, min severity=warning

| Bug type | Variants | Detected | Recall | Unrelated new findings |
|---|---|---|---|---|
| remove_decoupling | 6 | 6 | 100% | 0 |
| float_input | 6 | 6 | 100% | 0 |
| float_power_pin | 6 | 6 | 100% | 0 |
| supply_to_ground | 6 | 6 | 100% | 0 |
| rail_typo | 6 | 6 | 100% | 0 |
| remove_pullup | 6 | 6 | 100% | 0 |
| pullup_to_ground | 6 | 6 | 100% | 0 |
| pullup_wrong_rail | 6 | 6 | 100% | 0 |
| cap_undervoltage | 6 | 6 | 100% | 0 |
| short_led_resistor | 6 | 6 | 100% | 0 |
| remove_crystal_caps | 5 | 5 | 100% | 0 |
| **all** | **65** | **65** | **100%** | **0** |

Precision of new findings (point at the seeded bug): 100% (79 of 79)

Findings on the unmodified designs (not scored; may be real issues or false positives): StickHub 1, complex_hierarchy 2, ecc83-pp 0, interf_u 1, kit-dev-coldfire-xilinx_5213 1, pic_programmer 7, sonde_xilinx 1, video 5

Recall 65/65, 95% Wilson interval 94% to 100%. Strict recall (the finding also has the bug's category) 57/65, 78% to 94%.
Warnings and errors on the unmodified designs: 18 in total.
