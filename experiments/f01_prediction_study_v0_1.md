# Family 01 — Deterministic Onset Prediction Comparison v0.1

**Status:** computational analysis, no human study; **Core unchanged**.  
**Date:** 2026-11-15  
**Reproduction:** `python experiments/f01_prediction_models_v0_1.py` (Python 3.9+ standard library).  
**Sources:** `experiments/f01_pitch_v1.json`, `experiments/f01_stimulus_build_v0_1_1.py`.  
**Outputs (generated locally):** `generated_prediction/f01_prediction_results_v0_1.json` and `generated_prediction/f01_prediction_trace_v0_1.csv`.

## 0. Summary / 要約

**EN:** Four deliberately simple causal timing predictors were evaluated on the original 24-bar, 192-note Family 01 Low/Medium/High patterns. Each condition provides 168 within-bar next-onset forecasts (7 predictions per 8-note bar). On repeated motifs in the final 12 bars, a prefix-memory model reduced mean absolute timing error relative to a fixed isochronous baseline for Medium (44.64 to 27.98 ms) and High (83.71 to 34.75 ms), but not Low (11.16 to 16.25 ms). When each distinct motif was excluded entirely from the training motifs, the prefix-memory model no longer beat the baseline for any condition. This is evidence about deterministic **model behavior on this constructed stimulus**, not about human rhythm perception, musical coherence, conscious integration, or transfer learning.

**JP：** 既存Family 01の24小節・192音・L/M/H条件を変更せず、4種類の簡素な時間予測モデルを計算比較した。各条件について、小節内の次の発音位置を168回予測した。後半12小節では、既出パターンの接頭部分を利用するモデルがMedium/Highで等間隔基準モデルより低い誤差を示した。しかし未経験のリズム型を除外検証すると、その優位性は失われた。したがって、今回確認されたのは**限定された反復刺激に対する計算モデルの記憶利用**であり、人間の学習・意識・音楽的統合の実証ではない。

## 1. Source and invariants / 対象と前提

- 既存の音高順、単旋律、各小節8イベント、計24小節・192音、96 BPM、16離散スロット／小節を維持する。
- L/M/Hの時間配置は既存仕様を使用し、移動したイベント数はL=12/168、M=48/168、H=90/168である。
- 4小節ごとのA/B/C/D型は、24小節中それぞれ6回登場する（LではA/Bの時間配置が同一）。時間配置としての独立型数はL=3、M=4、H=4である。
- 各モデルには**小節境界、16位置の時計、発音イベントの小節内番号、過去に観測した発音位置**を入力する。音楽を初めて聴く人間がこれらを正確に知っているとは仮定できない。この実験は、実際の聴取者に対して有利な情報を持つ理想化された予測課題である。
- 予測対象は、同じ小節における次の発音時刻である。小節内7回の予測×24小節＝168件／条件。小節をまたぐ最後の循環間隔は誤差評価から除くが、平均間隔モデルの学習では当該小節が完了した後に加える。
- 主指標は平均絶対誤差（MAE、ms）である。グリッド1位置=156.25 ms。小さいほど予測が正確である。

## 2. Models / 比較モデル

| Model ID | What it predicts | Available information |
|---|---|---|
| `fixed_grid` | 発音番号jの次は基準位置 `2(j+1)` | 完全等間隔仮説 |
| `running_interval_mean` | 最後に観測した時刻＋過去の循環間隔の算術平均 | 過去に確定した発音間隔 |
| `ordinal_template` | 以前の小節における同じ発音番号の平均位置 | 過去の完了小節 |
| `prefix_memory` | 現在までの小節内発音位置が完全一致した過去小節の次位置の平均。該当なしならordinal平均 | 既出パターンの接頭部分 |

どのモデルも、その予測より未来の発音位置を参照しない。文字A/B/C/Dという内部パターン名も入力しない。ハイパーパラメータの調整は行わず、誤差が小さい設定を後から選択しない。

## 3. Chronological evaluation / 時系列逐次評価

**主たる比較：後半12小節（13〜24小節）、84予測／条件**

| Condition | `fixed_grid` MAE | `running_interval_mean` MAE | `ordinal_template` MAE | `prefix_memory` MAE |
|---|---:|---:|---:|---:|
| Low | **11.16 ms** | 16.78 ms | 17.17 ms | 16.25 ms |
| Medium | 44.64 ms | 83.99 ms | 57.40 ms | **27.98 ms** |
| High | 83.71 ms | 106.59 ms | 89.42 ms | **34.75 ms** |

`running_interval_mean` 等の中間値については、再現可能な実行結果JSONを正とする（表の丸め誤差に留意）。

この実験は逐次学習であり、13小節目の予測には1〜12小節のデータのみ、24小節目の予測には1〜23小節のデータを利用する。すでに聞いたパターンが後半で再登場するため、純粋な未経験パターンへの一般化実験ではない。

**反復パターンの学習曲線（`prefix_memory`、MAE）**

| Bars | Medium | High |
|---|---:|---:|
| 01–04 | 82.78 ms | 118.12 ms |
| 05–08 | 31.64 ms | 37.26 ms |
| 09–12 | 28.80 ms | 35.73 ms |
| 13–16 | 28.11 ms | 35.08 ms |
| 17–20 | 27.85 ms | 34.69 ms |
| 21–24 | 27.97 ms | 34.47 ms |

この改善は各パターンの**再登場後**に顕著である。ただし、これはアルゴリズム上の記憶であり、聴取者の認識が15〜20秒で変化したという探索的自己報告を説明・再現したものではない。

## 4. Never-seen motif holdout / 未経験パターン検査

各条件に存在する**異なる時間配置パターン**を1種類ずつ丸ごと学習データから除き、残りの種類で学習したモデルで除外パターンを評価する。モデルにパターン名は通知しない。条件ごとにL=3、M/H=4種類を1回ずつ評価し、各種類7予測とする。

| Condition | `fixed_grid` MAE | `prefix_memory` MAE | Comparison |
|---|---:|---:|---|
| Low | **14.88 ms** | 31.00 ms | 固定配置の方が正確 |
| Medium | **44.64 ms** | 83.71 ms | 固定配置の方が正確 |
| High | **83.71 ms** | 122.77 ms | 固定配置の方が正確 |

この検査では反復パターンを記憶する利点が消える。したがって、既出パターンへの予測改善と、未知パターンへ転移する規則の獲得は明確に区別される。

**重要：** 未経験パターン検査は人間の一般化能力を評価したものではなく、独立した少数の人工パターンを使った計算診断である。モデルが他の特徴量・学習アルゴリズムを持てば結果は異なり得る。

## 5. Audit / 学術的監査

**確認できること**
1. 既存Family 01のリズムには、音列が非等間隔でも厳密に反復される時間型が存在する。
2. 時間型の正確な接頭一致を記憶するモデルは、Medium/Highの再出現パターンについて固定拍モデルより高い予測精度を持つ。
3. 同じモデルが未知の時間型への転移能力を持つとは限らない。

**確認できないこと**
1. 人間の聴覚が実際にこの計算モデルを用いること。
2. 音楽としてのまとまり、感情の明るさ、快楽、三層×三相、K、R、内的到達可能性、U構造の同型性。
3. 複雑なリズムほど学習すれば美的に優れること。
4. 小標本における心理学的な効果量、統計的有意性、母集団への一般化。

**先行試聴との関係：** 最初の自己試聴ではB=Lowを最もまとまった音楽と感じ、C=Mediumも音楽的だが明るく感じ、A=Highは聴取途中から音楽として捉え始めたと報告された。これは**別の探索的観察**であり、上記計算実験と因果的に結びつけない。特に既出パターンの学習と「音楽として認識された時点」の同一視を避ける。

## 6. Next investigation / 次工程

- **M1:** 新しい時間型でも予測性能が保たれるかを調べる、局所規則・階層・確率遷移を扱うモデルとの比較。
- **M2:** リズム型だけでなく音高位置・拍節位置・音楽のまとまりを独立変数化し、既存の音楽認知モデルと比較する。
- **M3:** いずれ独立参加者で反証可能な知覚予測を構築する。現時点で参加者募集は必須ではない。
- 実験の方法論資料とCoreを分離し、モデル採用結果のみに基づいてCore定義を変更しない。

**Research conclusion:** 本実験が支持する限定的な命題は、「非等間隔な時間配置であっても、反復構造は計算的な予測の改善に利用可能である。ただし、当該改善が未知パターンへの一般化を意味するとは限らない」である。
