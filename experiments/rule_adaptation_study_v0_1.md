# Rule Adaptation Diagnostic v0.1 — Results and audit

Date: 2026-12-05
Status: synthetic computational diagnostic; no human evidence.

## P0 reproducibility
Archived CSV route rerun with code blob 4d898b43faeb6c1ee373f0069e6e3c0981961d7b. All three input SHA-256 values match published summary. Full JSON and 3395-row trace byte-identical to archive. All 40 published MAE entries match. Generator-import route not rerun.

## P1 design
Enumerate length-16 binary offset motifs with eight -1 and eight +1 values. A has at least 11 equal adjacent pairs; B at most 4. Pools 408 and 1290. Onsets 3*j+offset+1 are increasing. Marginal offsets matched; IOI and pool sizes not matched. For each Python random seed 0..99 shuffle each pool using random.sample. Train on first 12 A motifs; held-out A next 24, B first 24. Cases: train twice, held-out A, first 12 held-out A then 12 B, first 12 A then first B then A indices 13..23. Predict 15 events per motif, 24 motifs per case. First event supplied. No future observations used by predictors.
Fixed probability .5; prefix memory Laplace-smoothed exact prefix matches in training; static persistence q=(1+equal adjacent pairs in training)/(2+180); B candidate persistence 1-q. Adaptive two-state filter starts B weight zero, updates weight to .05+.90*w at each motif start, then Bayes update after each observed event. Alarm at motif end if w>.9. This is a working likelihood, not the true constrained generator distribution. B candidate supplied in advance. Parameters chosen for this exploratory diagnostic, not independently preregistered.

## Results
Mean log loss (nat), fixed / memory / static / adaptive:
- Repeat: .693147 / .427859 / .555502 / .558921
- Transfer: .693147 / .676337 / .556874 / .560293
- Switch: .693147 / .710567 / .842794 / .564887
- Outlier: .693147 / .678907 / .580789 / .576060

Switch post-change loss: .693147 / .745769 / 1.131119 / .571886.
All 100 switch runs alarm at first B motif end. No alarms in 2400 transfer motifs. All 100 isolated B motifs alarm, all clear at next A motif end. Switch and outlier share identical observations through first B; permanence cannot be inferred at that point. Detection is not proof of durable adaptation. Two local runs yielded identical JSON SHA-256 1d770a6958241314bd97c2a7dc6745a071d116a182671d07b77b70cb655feb52. Full executable and trace retained in local research bundle; this document is a summary, not a complete executable archive.

## Interpretation and next gate
反復記憶・同一規則への転移・候補規則間の適応は、本人工課題において分離された。適応モデルは既知候補の切替器であり、未知規則の発見器ではない。例外と持続変化の初期識別は不可能であり、警報の解除と持続的な規則確定を区別する必要がある。次は弱い規則差、確率的例外、候補外規則、持続確認の遅延と誤警報のトレードオフ、連続更新モデルおよび制約を知るベースラインを比較する。人間の意識・心理・U構造・現実成立の実証とは扱わない。Core and F01 unchanged.

## 2026-12-19 audit note / 監査追記

[Original script](rule_adaptation_v0_1.py) and [digest check](audit_phase1.py) are now available. In the JSON, detected counts switch detections only. For isolated outliers inspect trace[].alarms[12] and [13]. 単発条件の detected = 0 は警報なしを意味しない。第13モチーフの警報と第14モチーフの解除は全100試行で確認した。[Audit](phase1_audit_v0_1.md)
