# Phase 1-C — どの音の関係を予測に使うか / Adaptive weighting of timing relations

2026-12-16 · [事前計画 / Plan](rule_adaptation_protocol_v0_3.md) · [1-B](rule_adaptation_study_v0_2.md) · [Python](rule_adaptation_v0_3.py) · [CSV](rule_adaptation_v0_3.csv)

## 音楽上の問い

基準より早い音を E、遅い音を L とする。たとえば次の16音では、早い音と遅い音が各8回、隣同士で同じ方向にずれる箇所がともに15か所中5か所である。

| 例示用の系列 | ひとつ飛ばして同じ方向にずれる箇所 |
|---|---:|
| LLEL LELE ELEE LEEL | 5 / 14 |
| LLLE LELE LELE EEEL | 11 / 14 |

空白は読みやすさのためである。1-Bのモデルは両者に等しい確率を割り当てる。今回は、離れた音の関係に置く重みを変えることで、次の16音全体の予測が改善するかを検査した。

## 主結果 / Primary comparison

Aは隣り合うずれが同方向になりやすく、Bは交互になりやすい。C2ではBの各モチーフと隣接一致数をそろえ、ひとつ飛ばしの一致を増やした。βはAとBの差を調節する。各行1,000組の試行である。損失は小さいほどよい。

| β | AB | 複数候補の適応モデル bank | bank − AB | 対応のある95%区間 |
|---:|---:|---:|---:|---:|
| 0.2 | 0.584798 | 0.546319 | −0.038479 | [−0.039562, −0.037397] |
| 0.6 | 0.557907 | 0.529516 | −0.028391 | [−0.029388, −0.027394] |

両区間の上限が0を下回り、事前基準を満たした。区間は指定した生成条件下での乱数による変動を示す。人間集団への推定ではない。

## 何が効いたか / Controls

β = 0.6 の中央12モチーフの平均損失。C3では二つ飛ばした関係を強めた。

| 予測モデル | A継続 | C2 | C3 |
|---|---:|---:|---:|
| AB（従来） | 0.544968 | 0.557907 | 0.557907 |
| adapt2（追加候補はひとつ飛ばしのみ） | 0.546324 | 0.518684 | 0.560316 |
| staticBank（候補の重み固定、事後追加） | 0.545751 | 0.551014 | 0.549984 |
| bank（候補の重み更新） | 0.546381 | 0.529516 | 0.522065 |

- C2だけなら、ひとつ飛ばしを常用する fixed2 が0.507001で最も低い。A継続では0.576175に悪化した。候補を増やす利点は、使うべき関係が変わる条件で評価する必要がある。
- C2で正しい追加候補の予測時の重みが一度でも半分を超えた試行は bank で903件、adapt2 で998件。該当試行の平均初回位置は6.93番目と4.29番目である。bank では各候補の初期重みも小さいため、候補数だけの効果は分離できない。
- bank がいずれかの追加候補を過半とした試行は、A継続で190件、Bで184件、C2を1回だけ入れたBで221件。区間に入る前の観測も影響する。単発の例外だけに起因する件数とはいえない。
- C2からAに戻ると、bank の損失はABより平均0.007347大きくなった。追加候補のいずれかが過半となった試行は、復帰後の最初の予測で915件、12番目で109件である。最初の予測時点では復帰を示す入力がまだない。Aへの復帰と追加関係の消失を同時に行ったため、次はC2からBへの復帰も比較する。
- 候補と参照距離は研究者が与えた。示せたのは既知の関係の重み更新である。新しい関係の自律的発見、聴き手の認識変化、音楽らしさ、時間理論の実証は範囲外である。[接続仮説](../bridges/observer_reconfiguration_v0_1.md)は維持する。

## Methods and audit

Run `python rule_adaptation_v0_3.py` beside [the 1-B module](rule_adaptation_v0_2.py) with Python 3.12.16 and the standard library. The [plan](rule_adaptation_protocol_v0_3.md) was committed before simulation (2c3a762). We subsequently added staticBank to isolate weighting from candidate availability. The other 220 rows remained byte-identical. Two final runs produced identical 240-row CSVs, SHA-256 `1b2e24cded6e0af4ff3e056c7de12fd6735095661754e08b5a20446fa068a392`.

For each β and seed, use the planned A/test/A streams. An offset match at distance d contributes one to $n_d$. Draw C2 and C3 within each paired B stratum of equal $n_1$ with weights $\exp(0.9 n_d)$. The first seven predictors are carried over from 1-B. They give exactly equal losses on the paired B, one, C2 and C3 sequences, checked by assertion. This equality concerns the predictors, not the raw sequences.

Under AB the conditional distribution within a stratum is uniform. Multiply its predictive mass by a mixture of ratios $r_d=\exp(±0.6 n_d)/E[\exp(±0.6 n_d)\mid n_1]$ with a uniform conditional expectation and null ratio 1. This preserves the adjacent-count marginal. For adaptive models, shrink the previous posterior 5% toward the starting weights, predict, then multiply weights by observed ratios and renormalize. AB updates independently. staticBank always uses the starting weights. The bank improved over AB for C2 at both strengths and over staticBank on C2 and C3. It incurred losses on stable A, B and return to A. The supplied candidates already include the relevant distances. The result supports conditional reweighting in this generator family.

CSV: test and return are 12-motif blocks. Loss is mean −ln(2P)/15 per remaining onset as in 1-B. Deltas subtract the named comparator. Intervals use paired seed differences ±1.96 standard errors, descriptive without multiplicity adjustment. any/first/last count runs with a non-null candidate above 0.5 at any, first or last prediction. target_hits counts runs exceeding 0.5 for the positive generating lag during C2/C3. target_time averages the first such prediction index among hits only. Empty cells are inapplicable or undefined. No listener data or independent validation on natural music.
