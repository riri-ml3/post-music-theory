# Phase 1-B — 例外の持続と規則の識別 / Persistence and rule identification

2026-12-16 · Exploratory synthetic diagnostic · [Phase 1-A](rule_adaptation_study_v0_1.md) · [Bridge](../bridges/observer_reconfiguration_v0_1.md)

### 問いと方法

16音の短いリズムで、各音が基準位置より1単位早いか遅いかを考える。早い音と遅い音は各8個である。隣同士でずれの向きが等しい回数を n1、ひとつ飛ばして等しい回数を n2 とする。Aは同じ向きが続きやすく、Bは交互になりやすい。前回と異なり全12,870通りが両規則で出現可能である。両分布をモデルに与え、規則の習得過程は扱わない。

最初の12モチーフはAである。続く12モチーフ内に、Bの事後確率が0.9を超える状態が連続 k 回に達した試行を数えた。判定履歴は区間境界でリセットしない。各条件1,000試行であり、同じ乱数系列を条件間で共有する。数値は区間内に一度でも条件を満たした割合である。単発条件でも後のAでの判定を含む。

| 条件 / Case | k=1 | k=2 | k=3 |
|---|---:|---:|---:|
| 強い差 / strong, A only | 2.2% | 0.2% | 0% |
| 強い差 / strong, B once | 18.8% | 2.8% | 0.2% |
| 強い差 / strong, B three times | 81.8% | 55.4% | 19.3% |
| 強い差 / strong, sustained B | 100% | 100% | 99.3% |
| 弱い差 / weak, sustained B | 58.4% | 37.0% | 23.5% |
| 強い差 / strong, lag2 | 98.0% | 89.6% | 69.4% |

強い差の持続Bで初回判定までの平均は2.593、3.797、5.071モチーフである。最後は未判定7試行を除く。確認を待つほど単発への反応は減ったが、弱い変化の見逃しは増えた。誤判定と遅延の費用を決めずに最適な k は選べない。

### 追加対照 / Post hoc control

候補外の規則でもB判定が多かったため、各モチーフの n1 を持続Bと一致させ、n2 が大きくなりやすい別の規則 matchedC を追加した。強い差では平均 n2 が7.4725から9.38617に変わった。全試行でモデルの判定履歴と損失は完全に一致した。モデルが n1 だけを用いるための数学的帰結である。同じ情報だけを何度確認しても、この二つを区別できない。人間が聞き分けられるかは未測定である。

### Reproduction and interpretation

Run `python rule_adaptation_v0_2.py` in this directory with Python 3.12.16, standard library. [Source](rule_adaptation_v0_2.py) · [48 rows of results](rule_adaptation_v0_2.csv). Two runs yielded identical CSV SHA-256 `474287512960636ccd33a52dfadb6f660accf8618daedbfa8c510a134302407b`.

- Onsets are $3j+1+x_j$ with eight offsets of each sign, $x_j=±1$. Sample with replacement using normalized weights $\exp(±β n_1)$ for A and B respectively, β = 0.2 or 0.6. lag2 uses $\exp(0.9 n_2)$. matchedC draws within each paired B count stratum using lag2 weights. Its marginal n1 law equals B by construction. Seeds 0–999. Cases 0.1 and 0.25 independently substitute B at that rate in the second half. One and three share the switch prefix through the final exceptional motif.
- Start in A. Bayesian B prior equals 0.05 plus 0.9 times the last posterior. Update after each full motif. Report any qualifying streak ending in motifs 13–24, including carried streaks. Mean hit index is conditional on a hit, counting from 1. Censored runs have no qualifying end. A hit need not indicate permanence. A transient B can be correctly detected yet incorrectly treated as permanent.
- Predict the entire next motif before updating. Compare uniform balanced, static A, exponentially smoothed B weight (initial zero, gain 0.25 on equal-prior B posterior), Bayesian mixture and hard B selection if the preceding streak qualifies, otherwise A. Score $-\log(2P(x))/15$ in nats per remaining onset, since the first sign has probability one half by symmetry. Mean over the second half. mean_n2 is the corresponding mean lag-two count. No independent model tuning or human trials.
- Under sustained strong B, Bayesian loss 0.557852 beat smoothing 0.564742 and hard k=1 at 0.591847. Under weak B, smoothing 0.583930 was slightly lower than Bayesian 0.584480. Stable strong A favored static A over Bayesian mixing. These descriptive comparisons establish no universal winner. Different generators and model knowledge preclude direct effect-size comparisons to Phase 1-A.
- Next test a lag-two predictor against the same baselines on fresh seeds, including stable A and sustained B. Reject a claimed gain if it disappears on held-out matchedC. Track false switches and prediction loss separately. Recognizing a supplied alternative does not demonstrate learning a new rule.
