# Family 01 — Unknown-Motif Generalization Audit v0.2

**Date:** 2026-11-16  
**Status:** Deterministic computational evidence only; no human study. Core is unchanged.  
**Code:** [f01_generalization_v0_2.py](./f01_generalization_v0_2.py)  
**Metrics:** [f01_generalization_summary_v0_2.json](./f01_generalization_summary_v0_2.json)

## Summary / 要約

**JP:** 既存のFamily 01（24小節・192イベント、L/M/H条件）を対象に、既出リズムの反復記憶と未経験リズムへの一般化を分離した。時間配置の異なるパターンを一種類ずつ学習対象から除くと、今回の四つの代替予測モデルはいずれも、等間隔予測を上回れなかった。しかし、人工的に作成した「ずれが持続する」リズム群では位相を引き継ぐモデルが優位となり、「一度だけずれる」群では逆転した。これらは計算モデルの性質に関する結果であり、人間の音楽知覚・意識・三相統合の実証ではない。

**EN:** Five fixed, causal next-onset predictors were tested on original F01 patterns. Isochronous timing achieved the smallest mean absolute error for every F01 condition under leave-one-unique-motif-out validation. Synthetic sustained-offset versus single-impulse controls reversed the advantage of phase-carry prediction. The distinction concerns model inductive biases, not human transfer learning.

## 1. Input and scoring / 前提

- Original Family 01 time grid: 16 slots per bar, 8 events, 24 bars, 96 BPM; one slot = 156.25 ms. Original pitches and pattern timing remain unchanged.
- Distinct time motifs: Low=3, Medium=4, High=4.
- Every predictor is told the correct bar clock and onset ordinal and may observe the prefix within the current bar. Real listeners need not know these idealized variables.
- Predict the next onset inside each bar, seven times per motif; evaluate mean absolute error in milliseconds (MAE; smaller means more accurate).
- A strict holdout removes a whole distinct motif from training; unique training motifs are equally weighted. The test motif never enters training, even through another repeated instance.
- The chronological companion predicts a new bar using only previous completed bars and stores a distinct motif only once.
- The shrinkage prior is fixed at 4 without tuning on test outcomes.
- Both tests concern timing only: no pitches, musical grouping, affect, R, K, U-structure or internal reachability are estimated.

## 2. Prediction models / モデル定義

Let j be the zero-based event ordinal and b[j]=2j the isochronous reference.

| Model | Operation |
|---|---|
| Fixed grid | Next onset is b[j+1] |
| Prefix memory | Mean next onset from exact-prefix-matched, distinct training motifs; fallback to the ordinal mean |
| Ordinal shrinkage | b[j+1] + sum of training offsets / (number of training motifs + 4) |
| Phase carry | b[j+1] + (observed position at j − b[j]) |
| Gap bigram | Mean next interval conditional on the preceding observed interval; add 4 pseudo-observations of a two-slot interval |

Note: The previous v0.1 memory model weighted repeated motif occurrences. This v0.2 test instead weights each *distinct* training motif once. Differences between their numerical results must not be interpreted as a newly acquired learning benefit.

## 3. Strict unseen F01 motif / 未経験リズムの予測

**MAE in milliseconds (smaller is better):**

| Predictor | Low | Medium | High |
|---|---:|---:|---:|
| Fixed grid | **14.8810** | **44.6429** | **83.7054** |
| Prefix memory | 33.4821 | 83.7054 | 122.7679 |
| Ordinal shrinkage | 19.8413 | 57.3980 | 97.2577 |
| Phase carry | 22.3214 | 83.7054 | 106.0268 |
| Gap bigram | 31.7549 | 91.6582 | 116.8251 |

**Verdict:** No tested alternative exceeds fixed-grid accuracy for these unseen F01 motifs. With only 3–4 unique patterns per condition, this is a limited negative finding—not evidence that no generalizable rhythmic rule exists.

## 4. Chronological last 12 bars / 反復学習の補助評価

84 predictions per condition/model, with only earlier completed *distinct* motifs available.

| Predictor | Low | Medium | High |
|---|---:|---:|---:|
| Fixed grid | **11.1607** | 44.6429 | 83.7054 |
| Prefix memory | 17.6711 | **26.9717** | **33.4821** |
| Ordinal shrinkage | 14.3495 | 50.2232 | 85.1004 |
| Phase carry | 16.7411 | 83.7054 | 106.0268 |
| Gap bigram | 25.6696 | 83.5785 | 106.6512 |

**Verdict:** Prefix memory improves Medium/High predictions on *previously seen* motif types, while failing on withheld new types. Repetition memory and unseen-pattern transfer are not interchangeable.

## 5. Synthetic counterexamples / 構造規則の反例検査

For seven artificial motifs indexed k=1..7, regular onset locations are b[j]=2j, with j=0..7.

- **Sustained phase:** onset j is b[j] plus 1 if j is greater than or equal to k; the shift persists.
- **Single impulse:** onset j is b[j] plus 1 only if j equals k; the shift disappears immediately.

Each family has seven legal eight-onset/16-slot motifs. Hold out one motif; train on the other six. These are *diagnostic artificial patterns*, not validated music stimuli.

| Predictor | Sustained offset | Single impulse |
|---|---:|---:|
| Fixed grid | 89.2857 | **22.3214** |
| Prefix memory | 56.8665 | 52.6148 |
| Ordinal shrinkage | 71.4286 | 35.7143 |
| Phase carry | **22.3214** | 41.4541 |
| Gap bigram | 35.6768 | 43.1149 |

**Independent combinatorial check:** Each family supplies 49 heldout predictions. In the sustained family, fixed grid makes 28 one-slot errors and phase carry 7. In the impulse family, fixed grid makes 7 one-slot errors and phase carry 13. Multiplying these counts by 156.25/49 reproduces the corresponding MAE values without running the prediction code.

**Interpretation:** Under identical event density and grid constraints, distinct temporal relations can favor opposite model assumptions.

## 6. Limitations / 境界

- No human data; no claim regarding listener prediction, recognition at 15–20 seconds, music coherence, brightness, pleasure, or subjective time.
- Fixed-bar and onset-ordinal information are idealized prior knowledge supplied to the algorithms.
- Family 01 has too few distinct motifs for a broad population claim; the synthetic examples are constructed controls, not random evidence about the world.
- No evidence for the universality of the three-phase music model, mathematical isomorphism to U-structure, or a causal mechanism for consciousness or sleep.
- The algorithm includes input validation, heldout-leakage assertions, negative tests for invalid patterns, and the synthetic control checks. Exact combinatorial counts independently confirm key counterexamples.

## 7. Next step / 次工程

The next test should distinguish (1) previously encountered exact motifs, (2) new motifs generated by the *same* constraint, and (3) new motifs produced under a *different* rule. Any future perceptual study must measure timing prediction separately from musical grouping and affect. No external participants are required for the next *computational-design* stage.

## 8. Reproducibility / 再現方法

Run from the GitHub repository root with Python 3.9+ (standard library only):

    python experiments/f01_generalization_v0_2.py --out-dir generated_generalization

The script reads the existing F01 pitch data and event generator and writes a detailed summary JSON plus full prediction trace CSV. For previously exported canonical CSV tables, the standalone equivalent is:

    python f01_generalization_v0_2.py --csv-dir canonical_events --out-dir results

The standalone analysis was executed on the previously archived canonical F01 event tables. Their SHA-256 hashes are recorded in the generated full JSON. The script and results are archived separately from the unaltered Core.
