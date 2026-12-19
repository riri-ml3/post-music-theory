# Phase 1-D — リズムの再登場と過去の経験 / Rhythmic recurrence and carryover

2026-12-18 · [Plan](rule_adaptation_protocol_v0_4.md) · [1-C](rule_adaptation_study_v0_3.md) · [Python](rule_adaptation_v0_4.py) · [CSV](rule_adaptation_v0_4.csv)

## 同じ続きを、異なる経験の後で予測する

16音を一つのモチーフとする。Bでは基準より早い音と遅い音が交互に現れやすい。C2はBと隣接一致数をそろえ、ひとつ飛ばしでずれの向きがそろいやすいようにした。C3では二つ飛ばしである。再登場するのは生成規則であり、モチーフは新たに抽出する。

全系列はAを12回経験した後、C2またはBを12回経験する。その後は比較する二系列に全く同じBを1、4、12回挟み、さらに同じ12モチーフを提示する。後続区間はC2、C3、Bのいずれかである。境界はモデルに知らせない。以下の差はC2経験群からB経験群を引いた平均予測損失であり、負ならC2経験群が有利である。B経験群にはBが長く続くため、比較の意味は過去のBをC2に置き換えた効果である。

## 主判定 / Primary results

1-Cと同じ初期配分への混合率 h = 0.05、間にBを4回挟んだ後の最初の4モチーフ。各条件1,000組。単位は最初の音を除く1音あたりの自然対数損失である。

| A/Bの差 β | C2再登場 / recurrence [95%] | C3へ移行 / new relation [95%] |
|---|---:|---:|
| 0.2 | −0.029851 [−0.030981, −0.028721] | +0.003087 [+0.002468, +0.003706] |
| 0.6 | −0.024138 [−0.025192, −0.023084] | +0.003621 [+0.003031, +0.004212] |

事前に定めた再登場時の利点と別規則への移行初期の干渉の判定をともに満たした。これは特定の区間と条件に限る。例えばBを12回挟むとC3の初期差は両βでわずかに負となった。

## 評価する期間による違い / Evaluation horizon

C2再登場、β = 0.6、h = 0.05。通算は間のBと後続12モチーフを等しく1回ずつ数え、先行経験区間は含めない。

| Bの回数 | 復帰直後4回 | 復帰後12回 | Bを含む通算 [95%] | 復帰の第1予測で既にC2が過半の件数（C2経験群） |
|---:|---:|---:|---:|---:|
| 1 | −0.033682 | −0.017620 | −0.015042 [−0.015362, −0.014721] | 794 / 1000 |
| 4 | −0.024138 | −0.013546 | −0.007248 [−0.007577, −0.006919] | 390 / 1000 |
| 12 | −0.007366 | −0.004710 | +0.000858 [+0.000626, +0.001091] | 48 / 1000 |

β = 0.2でも通算差は順に−0.017004、−0.007722、+0.001659となった。今回比較した3点から一般的な反転時点は決められない。間隔を長くすると、介在する観測数も評価区間の長さも増える。無音の経過時間は操作していない。

## 早さ、正確さ、保持の強さ / Timing and policy

- β = 0.6、Bが4回、h = 0.05で、C2再登場後にC2の予測重みが過半となる最初の位置の平均はC2経験群2.984、B経験群7.608であった。未到達を13とする。第1予測で既に過半が390件対1件であり、選び直す速さだけを表す指標ではない。
- 同条件のC3移行では、C3過半の平均位置は6.059対6.900である一方、C2経験群の最初の1回の損失差は+0.014996、最初の4回では+0.003621、12回では−0.000491であった。正しい候補の過半到達と、それまでの誤予測の大きさは別々に評価する。
- 同じC2経験系列で h を0.05から0.20へ変更すると、間のBの平均損失は0.007202減った。通算損失はその後もBなら0.003219減り、C2再登場なら0.006576増えた。h を0.005にするとC2再登場の通算損失は0.001539減り、C3移行では0.007775増えた。h の変更は先行経験を含む全区間の更新を変える。履歴の比較とは異なる介入である。

候補の集合は固定されている。過去の影響を弱める操作は候補の削除を伴わない。人間の記憶、睡眠、意識、物理的時間に関する実証は含まない。次は総モチーフ数を固定し、間に挟むBの位置を変える対照と、現在の予測重みをそろえて過去の情報を別に保持するモデルを検討する。

## Reproduction and interpretation

The primary gate passed for both recurrence benefit and early interference under the specified 4-motif gap. With 12 intervening motifs the recurrence benefit persisted on the probe alone but reversed when intervening losses were included. Earlier majority selection can coexist with higher early loss. These are synthetic, horizon-dependent effects of experience in a supplied candidate set. No autonomous rule discovery or human forgetting was measured.

Run `python rule_adaptation_v0_4.py` beside the [1-B](rule_adaptation_v0_2.py) and [1-C](rule_adaptation_v0_3.py) modules. Tested with Python 3.12.16 and NumPy 2.3.5. Internal plan commit 92f9f40. Seeds 2000–2999, paired within each setting. Each step mixes bank weights with the initial distribution in proportion h before observing the motif. The AB filter is unchanged. The h = 1 check compares identical suffixes only. An initial assertion mistakenly included the intentionally different histories and was corrected before analysis. Exact suffix equality passed. Checks also verify adjacent counts, equal pre-probe lag 2/3 weights across futures and agreement with 1-C bank losses for the first seed per condition within 1e−12. Two completed runs yielded identical CSV SHA-256 `440f8d48fa3de6df5fcd2eb5a541d9defb26be8c0add8067d18bdeaa7907c06d`.

CSV has 144 rows. gaploss, first, early, probe12 and combined are mean losses during the gap, probe positions 1, 1–4, 1–12 and gap plus probe respectively. Suffixes hist and policy subtract the matched B-history or h = 0.05 reference. lo and hi are paired mean ±1.96 Monte Carlo standard errors across seeds, without multiplicity adjustment. Shared streams imply correlated comparisons. hits counts runs ever above 0.5 for the positive target lag before a probe prediction, already counts those above at the first prediction, first_or_13 averages the first position with misses coded as 13. These fields are empty for B. Gap metrics repeat across futures.
