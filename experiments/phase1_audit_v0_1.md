# Phase 1-A–1-E 総合監査 / From timing prediction to musical grouping

2026-12-19 · [Core](../post_music_theory.md) · [Roadmap](../bridges/research_integration_roadmap_v0_1.md) · [Measurement audit](measurement_audit_v0_1.md)

## 1. 判定 / Decision

対象はmain c3288c5上の1-Aと、PR #1 f5a04a1までの1-B〜1-Eである。探索的な人工系列の研究記録として統合を推奨する。音楽の定義、知覚の因果機構、聴取者の内的状態の実証には昇格しない。CoreとF01の定義は維持する。本監査は同じ研究環境での再実行と追加検査であり、独立追試ではない。

[1-Aの元コード](rule_adaptation_v0_1.py)を保存済みの実験一式から復元した。リポジトリ直下で `python experiments/audit_phase1.py` を実行する。Python 3.12.16、NumPy 2.3.5。作業用の一時ディレクトリにコードだけをコピーして再生成する。[監査コード](audit_phase1.py)は1-AのJSONのSHA-256、警報履歴、1-B〜1-EのCSV全6件・計720データ行のバイト一致、下記の位置情報の検査を行う。別環境の浮動小数点や出力形式による差は個別に検討する。720は独立標本数ではない。

## 2. 主張別の監査

| 段階 | 再確認した結果 | 解釈上の制限 |
|---|---|---|
| [1-A](rule_adaptation_study_v0_1.md) | 単発・持続とも最初のBで100/100が警報。単発は次のAで全解除 | 入力履歴が一致する間は、同一の因果的予測器に区別できない。JSONの detected はswitchだけで集計する。outlierの0を警報なしと読まない |
| [1-B](rule_adaptation_study_v0_2.md) | 強い差で単発時の区間判定率は連続1→3回で18.8→0.2%。弱い持続変化の検出も58.4→23.5%に低下 | 判定は後続Aを含む。区間冒頭に継続中の判定も含む。初回時刻は検出試行に限定。matchedCは事後対照 |
| [1-C](rule_adaptation_study_v0_3.md) | C2でbankのAB比損失差はβ順に−0.038479、−0.028391。安定Aでは逆に増加 | 用意した特徴の重み更新。参照距離の発見は未検査。staticBankは事後追加 |
| [1-D](rule_adaptation_study_v0_4.md) | 介在Bが4個のときC2経験はC2復帰直後に有利、C3移行直後に不利。Bが12個ならC2復帰時も通算で不利 | 間の観測数と通算窓の長さが共変。最初から重みが高い場合も早期到達に含む |
| [1-E](rule_adaptation_study_v0_5.md) | 48個に固定。再登場で条件付き利用が非利用に勝ち、B継続で常時利用に勝つ。時点交換対照で再登場時の優位性は確認できない | 保存位置は実験者が指定。各比較の相手が異なる。保存内容の交換は読み出し頻度も変える。1-Dの比較をそのまま再現したものではない |

1-Aは音ごとの予測、1-B以降は16音全体の確率による採点である。後者では先頭の符号が対称であるため、先頭を条件とした残り15音の平均対数損失に換算できる。全体の損失は、各位置で同じ予測が生じることを意味しない。生成分布と予測器に与えた知識も異なり、段階間の数値を性能向上の系列とは扱えない。

ロードマップP1のうち、学習・評価系列の分離は1-Aの転移条件で行った。1-B以降は復元抽出で既知の分布を使うため、未出モチーフへの一般化を示す試験ではない。1-C以降で乱数種を更新しても生成族は共有される。事前計画は内部記録であり、区間は乱数による標本変動のみを表す。記憶、意識、睡眠などの接続仮説には個別の証拠が必要である。

## 3. 追加検査 — 同じ予測得点でも区切りの位置が違う

Eを基準より1単位早い音、Lを1単位遅い音とする。第j音は0始まりで $3j+1+x_j$、$x_j$ は−1または+1。次の2例は中央の2音だけが異なる。

| 16音（空白は表示用） | 第7→8、8→9、9→10音の発音間隔 | 距離1〜5の一致数 |
|---|---|---|
| EEEE LLLE LLLL EEEL | 1、5、3 | 10、7、4、5、6 |
| EEEE LLLL ELLL EEEL | 3、1、5 | 10、7、4、5、6 |

早い音と遅い音を各8個含む12,870列を全列挙した。距離1〜5の一致数の組は2,571通りである。8→9音をELからLEへ入れ替えて一致数の組が保たれるペアは80組である。各ペアで発音間隔の度数も一致する。中央以外の隣接間隔も変わるため中央1点だけの因果操作ではない。

1-BのA/B分布は距離1の一致数で決まり、1-C以降の追加候補は距離1の一致数で条件づけた距離2〜5の一致数で決まる。したがって同じ履歴・同じモデル状態でこの2例を差し替えても、これらのモデルのモチーフ確率と更新後の重みは一致する。1-Aの接頭辞記憶には適用しない。局所の間隔、各音の条件付き確率、聴き手が報告する境界の一致は導けない。80組は探索的に抽出した対照候補である。

## 4. 音楽本論に何を戻せるか

Core命題P1の時間組織について、規則の持続、逸脱、離れた音の関係、再登場を操作できた。時間組織だけで音楽と判定できる条件は未確定である。P2の即時性は反応時間を測定していない。P3・P4の内的到達可能性とその情報質量には独立した状態測定が必要である。候補重みや損失をその代理とする根拠は得ていない。P5・P6の歴史的・工学的主張はこの実験の対象外である。

「ひとつ」を分けて問う。①同じ音の流れを追えるか、②どこでひとまとまりが終わるか、③離れた部分が同一の曲に属すると感じるか、④音楽と判断するか。複数の声部があり、途中に明瞭な区切りがあっても、全体を一曲と判断することは論理的に両立する。好み・快さも別に測る。F01は音高順をそろえたが、時間配置で各音の拍節上の位置も変わる。旋律や調性の独立効果を1-A〜Eから推定できない。

## 5. 次の判断条件 / Next gate

1. ロードマップP2に沿い、入力を発音時刻だけに制限する。基準格子、先頭、16音の区切りを伏せ、速度・開始位相を変更する。拍の周期・位相、強拍のまとまり、フレーズ境界を別々に出力する。既知の格子を与えた対照と、直近間隔のみの対照を置く。複数解と半・倍テンポを報告する。
2. 上の80組は診断用に留める。規則や閾値を調整する前に別の長さ・別系列で評価集合を固定する。次音予測を将来情報なしで採点し、局所的な区切り候補がどう移動するかは別に記録する。長い間隔を正解ラベルにして長い間隔の検出器を正当化しない。格子を伏せると効果が消えるなら、既知の区切りに依存する結果に限定する。
3. 後続段階で音高順の保存・移調・音程の変更と、リズムの保存・変更を交差させる。拍節との相互作用を報告する。音楽以外の系列でも同様の予測改善があれば一般的な系列学習として扱う。知覚の判定には独立した聴取記録が必要であり、現段階で参加者募集は行わない。

### Related evidence / 参考となる実験

- [Bregman et al., 2000](https://pubmed.ncbi.nlm.nih.gov/10909253/) — ratings of a coherent auditory stream in alternating tones.
- [Nozaradan et al., 2011](https://pubmed.ncbi.nlm.nih.gov/21753000/) — binary and ternary imagery over a beat, with different EEG periodicities.
- [Listeners lengthen phrase boundaries in self-paced music, 2016](https://pubmed.ncbi.nlm.nih.gov/27379872/) — dwell times at phrase boundaries in a self-paced chord task.

These examples motivate separate endpoints. None validates the synthetic generators or establishes a sufficient condition for music.

### English decision summary

The archived 1-A digest and all six CSVs reproduce locally. Preserve this work as synthetic diagnostics. The models receive motif boundaries and candidate representations. Their scores cannot establish musical unity, autonomous feature discovery, or effects on internal reachability. Across 12,870 balanced sequences the five match counts have only 2,571 distinct values. Exactly 80 pairs preserve them after swapping the central EL to LE, changing the central onset interval from 5 to 1. The matched probabilities concern whole motifs, not the perceptual or conditional response to each onset. Next infer pulse and phase without the grid, separate grouping from stream count and musicality, and retain multiple interpretations when evidence is ambiguous.
