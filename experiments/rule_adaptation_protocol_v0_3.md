# Phase 1-C — 比較計画 / Comparison plan

2026-12-16 · Frozen before running 1-C. Internal design record, no external preregistration. [1-B](rule_adaptation_study_v0_2.md)

隣り合う打点のずれの一致数をそろえた二系列について、ひとつ飛ばした関係を使うと予測が改善するかを調べる。固定した特徴の効果、観測に応じた重み更新の効果、複数の候補から選ぶ費用を区別する。候補の自律的発見は扱わない。

- Reuse balanced motifs, A/B, β = 0.2 and 0.6. Use 1,000 fresh seeds 1000–1999 per strength. Each stream contains 12 A, 12 test, then 12 A motifs. Pair the flanks across cases. Middle block: A, B, matchedC (conditional lag 2 tilt +0.9 given each B adjacent count), one matchedC followed by 11 B, or analogous lag 3 tilt +0.9. Sample with replacement.
- Preserve 1-B A/B Bayesian prediction. Multiply conditional motif probabilities within adjacent-count strata by normalized exponential tilts. Compare no tilt, fixed lag 2 (+0.6), constant 50:50 mixture of these, adaptive mixture of these, and adaptive bank (null plus lags 2–5, each ±0.6). Adaptive prior starts at 0.5 null, remainder uniform. Before each prediction reset 5% toward this prior. Update after scoring. No boundary signals.
- Primary comparison: bank minus unchanged A/B log loss on matchedC (nats per remaining onset, paired by seed). Report both strengths separately. Require the upper endpoint of each descriptive 95% paired normal interval below zero for consistent improvement. No universal superiority claim. Include uniform, static A, EWMA and hard k=1–3 references from 1-B.
- Secondary checks: fixed vs adaptive, cost of additional candidates, return loss, false selection on A/B and transient response. Count a selection when a single non-null component has predictive weight above 0.5. Report any such selection per block, correct-lag positive selection and first such prediction conditional on selection. Distinguish events from prediction quality. These are simulations with shared design assumptions, not listener data.
