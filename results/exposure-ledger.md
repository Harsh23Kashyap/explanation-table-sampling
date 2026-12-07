# Exposure ledger

| Date | Data | Rows | What was run | Seen by | Purpose |
|---|---|---|---|---|---|
| 2026-12-02 | Exercise table (Table 1 of the paper) | 14 | unit tests | design | check the reimplementation against the worked example |
| 2026-12-02 | adult.data | 32,561 | load and count distinct patterns only (436,414) | design | confirm the attribute choice; no explanation table, tree or gain was computed |
| 2026-12-02 | adult.test (development slice) | 16,281 | exact greedy k = 20, Flashlight s = 16 seeds 0 to 9, trees 2 to 20 leaves | design | baseline fidelity and discriminating-power check |

adult.data had no gain, ratio or tree value computed before the seal. Seeds 10 to 19 were not used on any data before the seal.
