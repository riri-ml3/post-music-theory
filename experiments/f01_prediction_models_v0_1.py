#!/usr/bin/env python3
"""Family 01: causal deterministic timing forecasts (v0.1).

No human listening data are generated or inferred.
Run from repository root:
    python experiments/f01_prediction_models_v0_1.py
Requires only the Python 3.9+ standard library, the existing F01 event
generator and pitch data. Output is written to generated_prediction/.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path

CONDITIONS = "LMH"
MODELS = ("fixed_grid", "running_interval_mean", "ordinal_template", "prefix_memory")
SLOTS_PER_BAR = 16
SLOT_MS = 156.25
EXPECTED_DEVIATIONS = {"L": 12, "M": 48, "H": 90}
EXPECTED_UNIQUE_MOTIFS = {"L": 3, "M": 4, "H": 4}


def checked(ok, message):
    if not ok:
        raise ValueError(message)


def read_source(script_dir):
    """Generate canonical event tables without editing the original files."""
    source = script_dir / "f01_stimulus_build_v0_1_1.py"
    pitch_source = script_dir / "f01_pitch_v1.json"
    spec = importlib.util.spec_from_file_location("f01_generator", source)
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    notes = generator.pitch_data(pitch_source)
    tables = {c: generator.build(notes, c) for c in CONDITIONS}
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
              for p in (source, pitch_source)}
    pitch_seqs = []
    bars_by_condition = {}
    for cond in CONDITIONS:
        events = tables[cond]
        checked(len(events) == 192, "unexpected event count")
        pitch_seqs.append([e["pitch"] for e in events])
        bars = []
        for bar in range(24):
            chunk = events[8 * bar:8 * (bar + 1)]
            checked(all(int(e["bar_index"]) == bar + 1 for e in chunk),
                    "bar ordering mismatch")
            checked(all(int(e["event_in_bar"]) == j + 1 for j, e in enumerate(chunk)),
                    "event ordinal mismatch")
            positions = tuple(int(e["onset_unit"]) - 16 * bar for e in chunk)
            checked(positions[0] == 0 and positions[-1] < 16, "bad bar boundary")
            checked(all(b > a for a, b in zip(positions, positions[1:])),
                    "non-increasing onset position")
            bars.append(positions)
        checked(len(set(bars)) == EXPECTED_UNIQUE_MOTIFS[cond],
                "unexpected unique motif count")
        deviations = sum(sum(a != b for a, b in
                             zip(p[1:], range(2, 16, 2))) for p in bars)
        checked(deviations == EXPECTED_DEVIATIONS[cond], "deviation mismatch")
        bars_by_condition[cond] = bars
    checked(all(p == pitch_seqs[0] for p in pitch_seqs[1:]),
            "pitch conditions differ")
    return bars_by_condition, hashes


def forecast(prefix, step, history, gap_sum, gap_n):
    """Use current observed prefix and earlier completed bars only."""
    constant = 2.0 * (step + 1)
    mean_gap = gap_sum / gap_n if gap_n else 2.0
    ordinal = (sum(p[step + 1] for p in history) / len(history)
               if history else constant)
    matches = [p[step + 1] for p in history
               if p[:step + 1] == prefix]
    memory = (sum(matches) / len(matches)) if matches else ordinal
    return constant, prefix[-1] + mean_gap, ordinal, memory


def prequential(bars, condition):
    past = []
    gap_sum, gap_n = 0.0, 0
    rows = []
    for bar_id, bar in enumerate(bars, 1):
        for step in range(7):
            guesses = forecast(bar[:step + 1], step, past, gap_sum, gap_n)
            actual = bar[step + 1]
            for name, guess in zip(MODELS, guesses):
                rows.append({"condition": condition, "bar": bar_id,
                             "next_event_in_bar": step + 2,
                             "model": name, "actual_slot": actual,
                             "forecast_slot": guess, "error_slots": guess - actual})
            gap_sum += actual - bar[step]
            gap_n += 1
        # The closing cyclic gap is known only after the bar ends.
        gap_sum += 16 - bar[-1]
        gap_n += 1
        past.append(bar)
    return rows


def score(rows):
    checked(len(rows) > 0, "empty evaluation set")
    n = len(rows)
    mae = sum(abs(x["error_slots"]) for x in rows) / n
    rms = math.sqrt(sum(x["error_slots"] ** 2 for x in rows) / n)
    accuracy = sum(abs(x["error_slots"]) < 1e-12 for x in rows) / n
    return {"n": n, "mae_slots": round(mae, 6),
            "mae_ms": round(mae * SLOT_MS, 4),
            "rmse_slots": round(rms, 6),
            "exact_rate": round(accuracy, 6)}


def unseen_motif_test(bars):
    """Train on other exact motifs; score each withheld motif once.

    Identifying held-out motifs for a split is not an input to the models.
    Test-time predictions receive the within-bar observed prefix but
    cannot learn from the held motif's future events or repetitions.
    """
    motifs = list(dict.fromkeys(bars))
    outcomes = {m: [] for m in MODELS}
    for held in motifs:
        training = [b for b in bars if b != held]
        gaps = [v for p in training for v in
                [*(p[j + 1] - p[j] for j in range(7)), 16 - p[-1]]]
        for step in range(7):
            estimates = forecast(held[:step + 1], step,
                                 training, sum(gaps), len(gaps))
            for name, guess in zip(MODELS, estimates):
                outcomes[name].append({"error_slots": guess - held[step + 1]})
    return {m: score(v) for m, v in outcomes.items()}


def execute(out_dir, script_dir):
    bars_by_condition, hashes = read_source(script_dir)
    trace = [r for c in CONDITIONS for r in
             prequential(bars_by_condition[c], c)]
    summaries = {}
    for cond in CONDITIONS:
        subset = [r for r in trace if r["condition"] == cond]
        summaries[cond] = {
            "all_bars": {m: score([r for r in subset if r["model"] == m])
                         for m in MODELS},
            "last_12_bars": {
                m: score([r for r in subset
                          if r["bar"] >= 13 and r["model"] == m])
                for m in MODELS},
            "four_bar_blocks": [
                {"bars": [start, start + 3], "scores": {
                    m: score([r for r in subset if start <= r["bar"] <= start + 3
                              and r["model"] == m])
                    for m in MODELS}}
                for start in (1, 5, 9, 13, 17, 21)],
            "unseen_motif": unseen_motif_test(bars_by_condition[cond])}
    report = {
        "version": "F01_prediction_models_v0.1",
        "evidence_status": "deterministic forecast calculations; no human data",
        "assumptions": "known 16-slot bar clock, eight onsets per bar, event ordinal, ideal grid",
        "n_forecasts_per_condition": 168,
        "features": "observed current-bar prefix and previous completed bars; no future",
        "unseen_motif_test": "each unique pattern excluded from training in turn",
        "source_sha256": hashes,
        "models": list(MODELS),
        "by_condition": summaries}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "f01_prediction_results_v0_1.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (out_dir / "f01_prediction_trace_v0_1.csv").open(
            "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(trace[0]))
        writer.writeheader()
        writer.writerows(trace)
    print(json.dumps({
        c: {m: summaries[c]["last_12_bars"][m]["mae_ms"] for m in MODELS}
        for c in CONDITIONS}, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path,
                        default=Path("generated_prediction"))
    args = parser.parse_args()
    execute(args.out_dir, Path(__file__).resolve().parent)
