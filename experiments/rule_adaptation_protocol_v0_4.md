# Phase 1-D — 保持と再適応 / Carryover and readaptation

2026-12-18 · Internal plan recorded before simulation. [1-C](rule_adaptation_study_v0_3.md)

同じ後続リズムに対して、過去にひとつ飛ばしの関係を経験した場合と経験しなかった場合を比較する。候補は固定し、過去の観測が予測に及ぼす影響を調べる。忘却や記憶の生理機構は扱わない。

- Use the 1-C generator and bank, seeds 2000–2999 per β (0.2 and 0.6). Each stream has 12 A, 12 history motifs (C2 or paired B), a B gap of 1, 4 or 12 motifs and 12 probe motifs (fresh C2, C3 or B). Share the exact gap and probe across histories and match adjacent counts throughout. No boundary cue. Generate a common probe across gap lengths per seed.
- Keep the AB filter unchanged. At every step mix the previous bank posterior toward its initial distribution by h = 0.005, 0.05 (1-C), 0.20 or 1. The last is a history-free conditional component. Compare policies on identical streams. This intervention changes all updates. The history contrast within policy isolates prior exposure.
- Primary: at h = 0.05 and gap 4, compare C2 history minus B history mean loss over the first four probe motifs, paired by seed. Require both β-specific upper 95% normal endpoints below zero for a consistent C2 benefit. Separately require both lower endpoints above zero for C3 interference. Otherwise report inconclusive or different directions. Intervals quantify Monte Carlo uncertainty only.
- Secondary: all 12 probe motifs, first prediction, B gap cost and full gap-plus-probe loss, policy differences against h = 0.05, and correct positive lag weight above 0.5 before prediction. Score first selection at positions 1–12, misses at 13, and report hits and already-selected counts. A head start can reflect persistence. Check h = 1 history invariance and equality of pre-probe weights across futures. Track costs alongside speed. No claim of universal optimal retention.
