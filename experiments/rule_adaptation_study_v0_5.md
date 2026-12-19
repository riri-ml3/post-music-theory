# Phase 1-E — リズムの保存と読み出し / Storing and using a rhythm model

2026-12-18 · [事前計画 / Plan](rule_adaptation_protocol_v0_5.md) · [1-D](rule_adaptation_study_v0_4.md) · [接続仮説 / Bridge](../bridges/present_and_sleep_v0_1.md)

## 問いと方法

以前のリズムの特徴を保存しておき、現在の予測に使う強さを別に制御できるか。ここでの保存対象は16音の配列そのものではなく、どの距離の音同士に規則があるかを表す9候補の重みである。

各系列を48モチーフに固定した。最初の12はA。中央の24はBを12個と、ひとつ飛ばしの一致が多いC2または二つ飛ばしの一致が多いC3を12個とする。Cの後に残すBを1、4、12個に変え、最後の12は同種のCを新たに抽出したもの、もう一方のC、またはBとした。配置間で使うモチーフは同じである。Bの位置の変更はCに入る前の履歴も変える。無音時間や純粋な経過時間の操作ではない。

Cの終了時に実験者が保存時点を指定した。保存後も現在の重みは通常どおり更新し、保存内容は変更しない。読み出し時には保存時と現在の予測分布を半分ずつ混ぜる。直近2モチーフを保存分布が現在側の逐次予測の2倍以上の確率で説明したときだけ混ぜる方式を gated とした。最後の区間の開始や種類は知らせない。直近2個は保存後に限るため、Bが1個の条件では最後の区間の初回に読み出せない。

## 主結果 / Planned contrasts

Bを4個挟んだ場合の最後の12モチーフの平均損失差。単位は最初の音を除く1音あたりの自然対数損失。負なら条件付き読み出しが有利である。各βで1,000組、括弧内は対応のある95%モンテカルロ区間である。

| 後続と比較対象 / Probe and comparator | β = 0.2 | β = 0.6 |
|---|---:|---:|
| 同じ規則、読み出しなし fast | −0.002230 [−0.002369, −0.002091] | −0.001775 [−0.001907, −0.001643] |
| 同じ規則、保存したC2とC3の重みを交換 swapped | −0.002818 [−0.002984, −0.002651] | −0.002196 [−0.002345, −0.002047] |
| B継続、毎回読み出す always | −0.003553 [−0.003945, −0.003161] | −0.003110 [−0.003469, −0.002752] |

3項目とも事前基準を満たした。再登場時のfastに対する改善はC2とC3を分けても両βで見られた。swappedでは保存内容と読み出す頻度がともに変わる。保存するだけで予測に使わない場合、定義上fastと同じである。

### どの条件で不利か

β = 0.6、Bが4個の場合の後続区間の平均損失。小さいほどよい。

| モデル | 同じC | 別のC | B継続 |
|---|---:|---:|---:|
| 過去の影響を長く残す slow | 0.494769 | 0.521429 | 0.552209 |
| 1-Cの基準 ref | 0.498942 | 0.512736 | 0.548753 |
| 影響を早く弱める fast | 0.510561 | 0.514549 | 0.546843 |
| 毎回読み出す always | 0.502973 | 0.535562 | 0.550342 |
| 条件付き gated | 0.508785 | 0.514846 | 0.547231 |

同じCでは常時読み出しが条件付きよりよい。別のCとBでは条件付きが常時よりよいが、fastには及ばない。条件付きの読み出し率は順に20.87%、1.82%、8.91%。全48個でのgatedとfastの損失差は順に−0.000442、+0.000076、+0.000099である。評価区間を固定しても将来の規則によって利点の向きが変わった。1-Dとは比較するモデルも履歴も異なる。

## 事後の反証検査 / Post hoc timing check

条件付き方式の利点が各系列に合わせたタイミングにあるかを調べた。同じ履歴規則・後続条件の別試行と、読み出す時点だけを交換した。時点ごとの総読み出し数は一致する。各試行の回数は変わり得る。予測に使う保存内容は本人の系列のままとした。

再登場、Bが4個のとき、条件付きから交換対照を引いた差はβ = 0.2で+0.000240 [0.000091, 0.000388]、β = 0.6で+0.000050 [−0.000093, 0.000192]であった。**各系列の読み出し時点を適切に選べたという証拠は得られなかった。** この対照は後続条件をそろえた事後診断であり、未来を知らずに運用できる代替予測器ではない。次の比較では、同じ保存内容で固定混合率と条件付き混合を独立の試行群で評価する。

## Methods and reproducibility

The fast bank (h = 0.20) supplies both the saved posterior and the continuously updated active state. Reads affect predictions only. slow and ref use h = 0.005 and 0.05. The AB filter is common. We set the write boundary externally. No candidate creation, autonomous segmentation, human memory, sleep or subjective time was tested. All planned contrasts passed, but probe-specific winners differed. The post hoc schedule exchange gave no consistent evidence for individualized read timing on recurrence.

Run [rule_adaptation_v0_5.py](rule_adaptation_v0_5.py) then [rule_adaptation_timing_v0_5.py](rule_adaptation_timing_v0_5.py) beside v0_2, v0_3 and v0_4. Python 3.12.16, NumPy 2.3.5. Plan commit c12d504. Two runs per script produced identical CSVs. Tests cover matched adjacent counts, fixed motif multisets, identical prefix losses and first probe read decisions across futures, unchanged fast predictions without reads and equal aggregate read counts in the timing control.

- [Main CSV](rule_adaptation_v0_5.csv) — 108 rows. gap_loss, early, probe, full cover the intervening B motifs, first four probe motifs, all 12 probe motifs and all 48 motifs. Read rates refer to mixing the saved distribution. First read rate is measured at probe onset.
- [Contrasts](rule_adaptation_contrasts_v0_5.csv) — 162 rows. Differences by seed, split by history type or pooled. Same, other and B denote recurrence, alternative lag and baseline continuation.
- [Timing](rule_adaptation_timing_v0_5.csv) — 18 rows. Exchange schedules within 500 disjoint seed pairs differing by XOR 2. Use pair means for interval calculations. All intervals use mean ±1.96 standard errors without multiplicity adjustment. Conditions share seeds. Generalization to natural music remains open.
