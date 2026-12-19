# Post-Music Theory

## Overview

**EN**

This repository presents a foundational theoretical draft of **post-music theory**.

The central claim of this project is that music should not be reduced to entertainment, aesthetic decoration, or mere external meaning transmission. Instead, music is modeled here as a **structured temporal system that modulates the observer’s internal reachability distribution**.

Within this framework, music is treated as something that changes not only perception itself, but also which internal states become more reachable: memory states, emotionally stabilized states, meaning-bearing states, motivational states, and states of restored self-continuity.

Here, **post-music** refers to a future-oriented expansion of music beyond conventional listening-centered forms, toward a framework in which music functions as a measurable and designable modulation of internal reachability.

This repository currently focuses on the **core theoretical layer**.  
Detailed supplements, implementation notes, and experimental designs will be added incrementally.

**JP**

本リポジトリは、**ポスト音楽理論（Post-Music Theory）** の基礎理論ドラフトを提示するものである。

本研究の中心命題は、音楽を単なる娯楽、美的装飾、あるいは外的な意味伝達へ還元すべきではない、という点にある。本理論では、音楽を、**観測者の内的到達可能性分布を変調する構造化時間系**として扱う。

この枠組みにおいて音楽は、単に知覚内容を変えるだけではなく、どの内的状態がより到達しやすくなるか――すなわち、記憶状態、情動安定状態、意味形成状態、動機づけ状態、自己連続性回復状態など――を変えるものとして位置づけられる。

本リポジトリでいう **ポスト音楽** とは、従来の聴取中心的な音楽概念を越えて拡張された、未来志向の音楽概念を指す。より具体的には、音楽を、内的到達可能性を測定可能かつ設計可能に変調する枠組みとして捉えるものである。

現段階では、主として **中核理論層** を扱う。  
補論、実装ノート、実験設計などは今後段階的に追加する予定である。

---

## Current Status

**EN**

**Status:** Foundational draft / core theoretical outline (v0.1)

This repository is not intended as a finalized empirical theory at the current stage.  
It should be read as a structured theoretical foundation from which more explicit modeling, implementation, and falsifiability can be developed.

**JP**

**ステータス:** 基礎理論ドラフト / 中核理論アウトライン（v0.1）

本リポジトリは、現段階では完成した経験理論を提示するものではない。  
今後の定式化、実装、反証可能化へ進むための構造的理論基盤として読むべきである。

---

## Main Document

**EN**

The current main document is:

- [`post_music_theory.md`](./post_music_theory.md)

This file contains the minimal core formulation of the theory, including:

- the distinction between **sound** and **music**
- music as **modulation of internal reachability**
- internal reachability-information mass
- bodily / cognitive / integrative layers of musical effect
- the transition toward **post-music** as an engineering framework

**JP**

現在の中核文書は以下である。

- [`post_music_theory.md`](./post_music_theory.md)

この文書には、理論の最小中核として、主に以下が含まれる。

- **音** と **音楽** の区別
- 音楽を **内的到達可能性の変調** として捉える定義
- 内的到達可能性情報質量
- 音楽作用の身体層 / 認知層 / 統合層
- **ポスト音楽** を工学的枠組みとして位置づける導入

---

## Research Direction

**EN**

The broader direction of this project includes:

- quantitative modeling of internal reachability modulation
- structured non-linear rhythm design (including prime-based or zeta-related modulation)
- experimental comparison between periodic, structured non-linear, and noise-like rhythm streams
- integration with memory access, emotional regulation, and meaning formation
- future development toward post-music as measurable and designable dynamic gate modulation

**JP**

本研究の今後の方向性には、主に以下が含まれる。

- 内的到達可能性変調の定量モデル化
- 素数構造や ζ 関連変調を含む非線形リズム設計
- 周期リズム・構造化非線形リズム・ノイズ的刺激の比較実験
- 記憶アクセス、情動調整、意味形成との統合
- ポスト音楽を、測定可能かつ設計可能な動的ゲート変調として発展させること

---

## Note

**EN**

This repository is part of an ongoing theoretical research program.  
Definitions, notation, and document structure may continue to evolve as the framework becomes more explicit and testable.

**JP**

本リポジトリは、進行中の理論研究プログラムの一部である。  
定義、記法、文書構造は、理論がより明示的かつ検証可能になるにつれて、今後も更新されうる。

---

## Research Materials / 研究資料

**EN:** The following are *methodological candidates* and mathematical notes for the first controlled rhythm study. They do not report participant data or validated psychological effects, and do not supersede the theoretical Core.

- [F01 candidate specification — 24 bars, 192 notes](./experiments/f01_pitch_v1.md)
- [F01 canonical pitch data (JSON)](./experiments/f01_pitch_v1.json)
- [F01 event-table generator and validation checks (Python)](./experiments/f01_stimulus_build_v0_1_1.py)
- [Measurement and falsifiability audit](./experiments/measurement_audit_v0_1.md)
- [Euclidean rhythm and timing-design note](./experiments/euclidean_rhythm_note_v0_1.md)
- [F01 deterministic prediction comparison / F01予測モデル計算実験](./experiments/f01_prediction_study_v0_1.md)
- [F01 reproducible prediction code / F01計算実験コード](./experiments/f01_prediction_models_v0_1.py)
- [F01 computed metrics (JSON) / 計算結果JSON](./experiments/f01_prediction_results_v0_1.json)

**JP:** 以下は、第1段階のリズム比較に向けた**実験方法論の候補資料**および数学的補論である。人間を対象とする実験結果や、音楽の心理的効果が実証されたことを意味しない。従来のCore定義を上書きしない。

- [F01候補仕様（24小節・192音）](./experiments/f01_pitch_v1.md)
- [F01共通音高データ（JSON）](./experiments/f01_pitch_v1.json)
- [イベント表生成・検査コード（Python）](./experiments/f01_stimulus_build_v0_1_1.py)
- [測定・反証可能性監査](./experiments/measurement_audit_v0_1.md)
- [ユークリッドリズムと時間配置の補論](./experiments/euclidean_rhythm_note_v0_1.md)
- [F01予測モデル計算実験（反復／未経験パターン）](./experiments/f01_prediction_study_v0_1.md)
- [F01再現用Pythonコード](./experiments/f01_prediction_models_v0_1.py)
- [F01計算結果JSON](./experiments/f01_prediction_results_v0_1.json)

**Reproducibility note / 再現性:** `python experiments/f01_stimulus_build_v0_1_1.py --self-test` はPython標準ライブラリのみを使用して、手元でL/M/HのCSVイベント表を生成・検査する候補コマンドである。GitHub上での自動CIテスト、音声レンダリング、聴取予備調査はまだ完了していない。


**Computational result / 計算実験の限定結果:** F01に含まれる既出時間型の繰り返しでは、接頭一致を利用する予測モデルがMedium/Highの時刻予測誤差を下げた。一方、学習から除外した未経験時間型では優位性が見られなかった。これは人工の予測アルゴリズムに関する計算結果であり、人間の音楽的認識・統合・意味形成を証明しない。

---

## F01 Generalization Audit v0.2 / F01未知時間型の一般化監査（2026-11-16）

**EN:** A deterministic experiment contrasts exact motif-memory with elementary structural timing rules on unseen F01 motifs. In strict leave-one-unique-motif-out tests, the fixed isochronous predictor outperformed the four alternatives on Low/Medium/High. Synthetic sustained-phase and single-impulse controls produce opposite model advantages. These are computer-model results only, not evidence of human perceptual integration.

**JP:** 既出パターンの反復記憶と未知時間型への一般化を分離した計算実験である。Family 01の未知時間型では等間隔予測が今回の比較モデルより正確であった。一方、持続するずれと単発のずれでは、最適な予測の前提が逆転した。これはアルゴリズム上の検証結果であり、人間の音楽経験・三相統合・U構造を実証しない。原本・Coreの定義は変更しない。

- [Study and falsification audit / 計算実験・反例検証](./experiments/f01_generalization_study_v0_2.md)
- [Reproduction script / 再現用Python](./experiments/f01_generalization_v0_2.py)
- [Numerical results / 結果JSON](./experiments/f01_generalization_summary_v0_2.json)

## Research integration roadmap / 研究統合ロードマップ

- [Research Integration and Bridge Roadmap v0.1](bridges/research_integration_roadmap_v0_1.md) — bounded hypotheses on internal meter, environmental adaptation, affective exploration and reality/music correspondence; next computational steps and decision gates. Core and F01 remain unchanged. / 内部拍節・環境適応・情動探索・現実経験との構造対応を分離して保持し、次の計算実験と判定条件を定める。未検証仮説を含む研究計画であり、実証結果ではない。

## Rule adaptation / 規則への適応

- [Phase 1 audit / 総合監査と音楽本論への接続](experiments/phase1_audit_v0_1.md) · [Reproduction checks / 再現検査](experiments/audit_phase1.py)
- [Phase 1-A — Synthetic baseline / 反復・転移・切替の計算実験](experiments/rule_adaptation_study_v0_1.md)
- [Phase 1-B — Persistence and rule identification / 例外の持続と規則の識別](experiments/rule_adaptation_study_v0_2.md) · [Python](experiments/rule_adaptation_v0_2.py) · [CSV](experiments/rule_adaptation_v0_2.csv)
- [Phase 1-C — Adaptive weighting of timing relations / どの音の関係を予測に使うか](experiments/rule_adaptation_study_v0_3.md) · [Plan](experiments/rule_adaptation_protocol_v0_3.md) · [Python](experiments/rule_adaptation_v0_3.py) · [CSV](experiments/rule_adaptation_v0_3.csv)
- [Phase 1-D — Rhythmic recurrence and carryover / リズムの再登場と過去の経験](experiments/rule_adaptation_study_v0_4.md) · [Plan](experiments/rule_adaptation_protocol_v0_4.md) · [Python](experiments/rule_adaptation_v0_4.py) · [CSV](experiments/rule_adaptation_v0_4.csv)
- [Phase 1-E — Storage and use / リズムの保存と読み出し](experiments/rule_adaptation_study_v0_5.md) · [Plan](experiments/rule_adaptation_protocol_v0_5.md) · [Timing control](experiments/rule_adaptation_timing_v0_5.csv)
- [Present experience and past information / 現在の経験と過去の情報](bridges/present_and_sleep_v0_1.md) — sleep hypothesis / 睡眠との接続仮説
- [Observer-relative problems and reconfiguration / 観測者にとっての問題の成立と構造の再構成](bridges/observer_reconfiguration_v0_1.md) — conceptual hypothesis / 接続仮説

These synthetic studies test prediction models. Human listening remains untested. / 人工系列による予測モデルの検査である。人間の聴取については未検証である。
