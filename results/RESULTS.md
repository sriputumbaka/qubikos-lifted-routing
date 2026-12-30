# Results: lifted embedding on the 40 shipped IBM Eagle QUBIKOS instances

Date: 29 December 2026. Machine: one Mac, one core per instance, four instances in parallel. Qiskit 2.6.3, rustworkx 0.18.1, Python 3.14. Inputs: github.com/UCLA-VAST/qubikos, examples/Eagle at commit 1653de2fe773f36a9af12b81ad642c8fdd0464dd (2025-04-29), 127 qubits, 4,000 cx each, planted optimum 5/10/15/20. The QUBIKOS paper describes the Eagle circuits with 3,000 two-qubit gates; the shipped files have 4,000.

Every "ours" count was confirmed by check_routed.py, an independent plain-Python replay (every gate on a coupler; original cx sequence reproduced exactly; SWAPs only permute). "LightSabre 1 trial" = preset pass manager level 0, layout and routing sabre, seed 0. "SabreLayout 200 trials" = SabreLayout(layout_trials=200, swap_trials=200, max_iterations=4, seed 0). ML-SABRE could not be run locally (package install blocked); its paper reports 33.76x on Eagle averaged over these 40 instances (arXiv:2505.24169, Fig. 7b).

| instance | planted optimum | ours (swaps) | checker | time s | LightSabre 1 trial | SabreLayout 200 trials |
|---|---|---|---|---|---|---|
| Eagle_5_4000_0 | 5 | 5 | OK | 1 | 4271 | 2645 |
| Eagle_5_4000_1 | 5 | 5 | OK | 0 | 3618 | 1801 |
| Eagle_5_4000_2 | 5 | 5 | OK | 0 | 2747 | 1788 |
| Eagle_5_4000_3 | 5 | 5 | OK | 0 | 2571 | 1652 |
| Eagle_5_4000_4 | 5 | 5 | OK | 0 | 3313 | 1753 |
| Eagle_5_4000_5 | 5 | 5 | OK | 0 | 3760 | 1884 |
| Eagle_5_4000_6 | 5 | 5 | OK | 0 | 2529 | 1531 |
| Eagle_5_4000_7 | 5 | 5 | OK | 1 | 3842 | 2581 |
| Eagle_5_4000_8 | 5 | 5 | OK | 0 | 3728 | 2265 |
| Eagle_5_4000_9 | 5 | 5 | OK | 0 | 2605 | 1655 |
| Eagle_10_4000_0 | 10 | 10 | OK | 1 | 4568 | 2599 |
| Eagle_10_4000_1 | 10 | 10 | OK | 1 | 4589 | 2856 |
| Eagle_10_4000_2 | 10 | 10 | OK | 1 | 4735 | 3029 |
| Eagle_10_4000_3 | 10 | 10 | OK | 3 | 4293 | 2830 |
| Eagle_10_4000_4 | 10 | 10 | OK | 1 | 4820 | 3093 |
| Eagle_10_4000_5 | 10 | 10 | OK | 2 | 4062 | 3060 |
| Eagle_10_4000_6 | 10 | 10 | OK | 1 | 4143 | 2545 |
| Eagle_10_4000_7 | 10 | 10 | OK | 1 | 4538 | 2580 |
| Eagle_10_4000_8 | 10 | 10 | OK | 1 | 5108 | 2908 |
| Eagle_10_4000_9 | 10 | 10 | OK | 0 | 4997 | 3121 |
| Eagle_15_4000_0 | 15 | 15 | OK | 1 | 5933 | 2177 |
| Eagle_15_4000_1 | 15 | 15 | OK | 1 | 4452 | 3352 |
| Eagle_15_4000_2 | 15 | 15 | OK | 2 | 3236 | 2263 |
| Eagle_15_4000_3 | 15 | 15 | OK | 1 | 5092 | 2542 |
| Eagle_15_4000_4 | 15 | 15 | OK | 15 | 5652 | 3750 |
| Eagle_15_4000_5 | 15 | 15 | OK | 1 | 5680 | 2353 |
| Eagle_15_4000_6 | 15 | 15 | OK | 1 | 4799 | 3024 |
| Eagle_15_4000_7 | 15 | 15 | OK | 17 | 6171 | 3607 |
| Eagle_15_4000_8 | 15 | 15 | OK | 1 | 5150 | 3133 |
| Eagle_15_4000_9 | 15 | 15 | OK | 1 | 5424 | 3511 |
| Eagle_20_4000_0 | 20 | 20 | OK | 1 | 6558 | 3076 |
| Eagle_20_4000_1 | 20 | 20 | OK | 2 | 6214 | 4318 |
| Eagle_20_4000_2 | 20 | 20 | OK | 1 | 6645 | 3179 |
| Eagle_20_4000_3 | 20 | 20 | OK | 1 | 6902 | 3132 |
| Eagle_20_4000_4 | 20 | 20 | OK | 3 | 5680 | 3071 |
| Eagle_20_4000_5 | 20 | 20 | OK | 2 | 6532 | 3775 |
| Eagle_20_4000_6 | 20 | 20 | OK | 3 | 5494 | 3261 |
| Eagle_20_4000_7 | 20 | 20 | OK | 1 | 6373 | 3677 |
| Eagle_20_4000_8 | 20 | 20 | OK | 2 | 5800 | 2914 |
| Eagle_20_4000_9 | 20 | 20 | OK | 3 | 6775 | 3493 |

k=5: 10 done, total swaps 50 vs optimum 50 (ratio 1.00); LightSabre 1-trial mean ratio 660x; 200-trial 391x
k=10: 10 done, total swaps 100 vs optimum 100 (ratio 1.00); LightSabre 1-trial mean ratio 459x; 200-trial 286x
k=15: 10 done, total swaps 150 vs optimum 150 (ratio 1.00); LightSabre 1-trial mean ratio 344x; 200-trial 198x
k=20: 10 done, total swaps 200 vs optimum 200 (ratio 1.00); LightSabre 1-trial mean ratio 315x; 200-trial 169x
