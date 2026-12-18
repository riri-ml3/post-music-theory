# Phase 1-E — 保存と予測への利用 / Storage and use

2026-12-18 · Internal plan before simulation · [1-D](rule_adaptation_study_v0_4.md)

保存する状態と現在の予測に使う状態を分ける。総観測数を固定し、保存内容と読み出しの効果を別々に比較する。保存時点を実験者が指定するため、区切りの自律的検出は問わない。

- Use 1-C motifs, β = 0.2 and 0.6, seeds 3000–3999. Each 48-motif stream has 12 A, the first 12−g of 12 B fillers, 12 history motifs, the remaining g fillers, then 12 probes. g = 1, 4, 12. Keep the actual motifs identical across placements. History is C2 on even seeds and C3 on odd seeds. Draw paired probes with matching adjacent counts for recurrence, the other relation, and B. Reuse paths across models.
- Compare continuous banks h = 0.005 (slow), 0.05 (1-C), 0.20 (fast). Use the same fast posterior for all archive arms. Save its copy immediately after history, including the null component. Do not write back. Compare no read (fast), always mixing 50% from the archive, gated mixing, and the same gate with archived positive lag 2 and 3 weights swapped. Never disclose probe onset or type to the gate.
- Start with two predictions using fast alone after saving. Then mix 50% only when the archive gives the preceding two motifs jointly at least twice the probability of the actual fast forecasts (product of two archive/fast conditional ratios ≥ 2). Recompute each step. AB is common. Assert identical pre-probe read decisions across futures and no effect before eligibility.
- Primary at g = 4 for both β separately: require upper 95% paired Monte Carlo endpoints below zero for gated minus fast and gated minus swapped on recurrent probe loss. Separately require gated minus always below zero on B probes for a suppression benefit. Assess each claim separately. Report costs on other probes, gaps and fixed 48-motif windows, and read frequency. Include lag-specific checks. Loss is 1-C nats per remaining onset. Secondary intervals are descriptive. No human memory, sleep, or physical time inference.
