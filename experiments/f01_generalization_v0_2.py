#!/usr/bin/env python3
"""F01 v0.2: fixed-rule, memorization and local-rule prediction tests.

Standard library, deterministic. No human perception is simulated.
In the GitHub repository: python experiments/f01_generalization_v0_2.py
For exported canonical events: python f01_generalization_v0_2.py --csv-dir canonical_events
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

MODELS = ('fixed_grid', 'prefix_memory', 'ordinal_shrink',
          'phase_carry', 'gap_bigram')
SLOT_MS = 156.25
PRIOR_STRENGTH = 4.0
BASE = tuple(range(0, 16, 2))
N_EVENTS = 8


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_bar(bar):
    require(len(bar) == N_EVENTS and bar[0] == 0, 'bad bar length or origin')
    require(all(isinstance(x, int) and 0 <= x < 16 for x in bar), 'invalid grid')
    require(all(a < b for a, b in zip(bar, bar[1:])), 'onsets must increase')


def load_family(csv_dir, script_dir):
    """Read archived canonical events or the original, unmodified generator."""
    source_hashes = {}
    if csv_dir is None:
        src = script_dir / 'f01_stimulus_build_v0_1_1.py'
        pitch = script_dir / 'f01_pitch_v1.json'
        require(src.exists() and pitch.exists(), 'canonical F01 sources not found')
        spec = importlib.util.spec_from_file_location('f01_source', src)
        generator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(generator)
        notes = generator.pitch_data(pitch)
        events = {c: generator.build(notes, c) for c in 'LMH'}
        source_hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (src, pitch)}
    else:
        events = {}
        for c in 'LMH':
            path = csv_dir / ('F01_events_%s.csv' % c)
            require(path.exists(), 'missing input ' + str(path))
            with path.open(encoding='utf-8', newline='') as f:
                events[c] = list(csv.DictReader(f))
            source_hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    bars_by_condition, pitches = {}, []
    for c in 'LMH':
        e = events[c]
        require(len(e) == 192, 'expected 192 events')
        pitches.append(tuple(row['pitch'] for row in e))
        bars = []
        for i in range(24):
            batch = e[8*i:8*(i+1)]
            require(all(int(x['bar_index']) == i + 1 for x in batch),
                    'wrong event-bar index')
            p = tuple(int(x['onset_unit']) - 16*i for x in batch)
            verify_bar(p)
            bars.append(p)
        bars_by_condition[c] = bars
    require(pitches[0] == pitches[1] == pitches[2], 'pitch sequence differs')
    require([len(set(bars_by_condition[c])) for c in 'LMH'] == [3, 4, 4],
            'unexpected unique pattern count')
    return bars_by_condition, source_hashes


def unique_patterns(bars):
    return list(dict.fromkeys(bars))


def predict(prefix, j, training):
    """Predict onset j+1 from observed prefix [0..j] and training only."""
    require(len(prefix) == j + 1 and prefix[0] == 0, 'invalid prefix')
    target = BASE[j + 1]
    fixed = float(target)
    exact = [p[j + 1] for p in training if p[:j+1] == prefix]
    memory = (sum(exact)/len(exact) if exact else
              sum(p[j + 1] for p in training)/len(training) if training else fixed)
    shift_sum = sum(p[j+1] - target for p in training)
    ordinal = target + shift_sum/(len(training) + PRIOR_STRENGTH)
    phase = target + (prefix[-1] - BASE[j])
    previous_gap = prefix[-1] - prefix[-2] if j >= 1 else None
    transitions = []
    for p in training:
        gaps = [b-a for a, b in zip(p, p[1:])]
        if j == 0:
            transitions.append(gaps[0])
        else:
            transitions.extend(gaps[k] for k in range(1, 7)
                               if gaps[k-1] == previous_gap)
    mean_next_gap = (2*PRIOR_STRENGTH + sum(transitions))/(
        PRIOR_STRENGTH + len(transitions))
    bigram = prefix[-1] + mean_next_gap
    return dict(zip(MODELS, (fixed, memory, ordinal, phase, bigram)))


def metrics(errors):
    require(bool(errors), 'empty evaluation')
    a = sum(abs(x) for x in errors)/len(errors)
    return {'n': len(errors), 'mae_slots': round(a, 8),
            'mae_ms': round(a*SLOT_MS, 4),
            'exact_fraction': round(sum(abs(x) < 1e-12 for x in errors)/len(errors), 6)}


def heldout_patterns(bars, case):
    """Each unique motif held out once, no duplicates in train/test."""
    motifs = unique_patterns(bars)
    err = {name: [] for name in MODELS}
    trace = []
    for idx, unseen in enumerate(motifs):
        train = [p for p in motifs if p != unseen]
        require(unseen not in train, 'motif leakage')
        for j in range(7):
            estimates = predict(unseen[:j+1], j, train)
            for model, guess in estimates.items():
                delta = guess - unseen[j+1]
                err[model].append(delta)
                trace.append({'test_family': case, 'split': 'unseen_motif',
                              'held_motif_index': idx+1, 'event_to_predict': j+2,
                              'model': model, 'true_slot': unseen[j+1],
                              'predicted_slot': round(guess, 8),
                              'error_slots': round(delta, 8)})
    return {k: metrics(v) for k, v in err.items()}, trace


def chronological(bars, case):
    """Only earlier complete bars are used; unique-template weighting."""
    history, err_all, err_late = [], {m: [] for m in MODELS}, {m: [] for m in MODELS}
    trace = []
    for i, p in enumerate(bars):
        for j in range(7):
            estimates = predict(p[:j+1], j, history)
            for model, guess in estimates.items():
                delta = guess - p[j+1]
                err_all[model].append(delta)
                if i >= 12:
                    err_late[model].append(delta)
                trace.append({'test_family': case, 'split': 'chronological',
                              'held_motif_index': i+1, 'event_to_predict': j+2,
                              'model': model, 'true_slot': p[j+1],
                              'predicted_slot': round(guess, 8),
                              'error_slots': round(delta, 8)})
        if p not in history:
            history.append(p)
    return ({'all_24_bars': {m: metrics(err_all[m]) for m in MODELS},
             'last_12_bars': {m: metrics(err_late[m]) for m in MODELS}}, trace)


def synthetic_patterns(kind):
    """Diagnostic counterexamples, not candidate musical stimuli.

    Switch index k is one of j=1..7 (first onset j=0 fixed).
    sustained: after k, every onset is +1 slot; impulse: only onset k is +1.
    """
    require(kind in ('sustained_phase', 'single_impulse'), 'unknown synthetic rule')
    bars = []
    for k in range(1, 8):
        p = tuple(2*j + (int(j >= k) if kind == 'sustained_phase'
                           else int(j == k)) for j in range(8))
        verify_bar(p)
        bars.append(p)
    require(len(set(bars)) == 7, 'duplicate synthetic motif')
    return bars


def countertests():
    test = [(0, 2, 4, 6, 8, 10, 12, 14)]
    require(predict((0,), 0, test)['fixed_grid'] == 2, 'baseline fail')
    require(predict((0, 3), 1, test)['phase_carry'] == 5, 'phase fail')
    require(predict((0, 2), 1, test)['phase_carry'] == 4, 'zero offset fail')
    for name in MODELS:
        require(abs(predict((0,), 0, []) [name]-2) < 1e-12,
                'unexpected empty-training prediction ' + name)
    try:
        verify_bar((0, 3, 3, 6, 8, 10, 12, 14))
    except ValueError:
        pass
    else:
        raise AssertionError('non-increasing pattern should fail')
    for family in ('sustained_phase', 'single_impulse'):
        require(len(synthetic_patterns(family)) == 7, 'bad synthetic family')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv-dir', type=Path)
    parser.add_argument('--out-dir', type=Path, default=Path('generated_generalization'))
    args = parser.parse_args()
    countertests()
    bars, hashes = load_family(args.csv_dir, Path(__file__).resolve().parent)
    out = {'version': 'F01-generalization-v0.2',
           'evidence': 'algorithmic and synthetic; not human perception',
           'evaluation': 'one full motif withheld; unique motifs equal-weighted',
           'prior_strength': PRIOR_STRENGTH,
           'source_sha256': hashes,
           'conditions': {}, 'synthetic_controls': {}}
    trace = []
    for c in 'LMH':
        unseen, t1 = heldout_patterns(bars[c], 'F01_'+c)
        chrono, t2 = chronological(bars[c], 'F01_'+c)
        out['conditions'][c] = {'unique_motifs': len(set(bars[c])),
                                'unseen_motif': unseen,
                                'chronological': chrono}
        trace.extend(t1 + t2)
    for kind in ('sustained_phase', 'single_impulse'):
        unseen, t = heldout_patterns(synthetic_patterns(kind), kind)
        out['synthetic_controls'][kind] = {'motifs': 7, 'unseen_motif': unseen}
        trace.extend(t)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    output_json = args.out_dir / 'f01_generalization_results_v0_2.json'
    output_csv = args.out_dir / 'f01_generalization_trace_v0_2.csv'
    output_json.write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    with output_csv.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(trace[0]))
        writer.writeheader()
        writer.writerows(trace)
    print(json.dumps({
        'F01_unseen_MAE_ms': {c: {m: v['mae_ms'] for m,v in out['conditions'][c]['unseen_motif'].items()} for c in 'LMH'},
        'synthetic_unseen_MAE_ms': {c: {m: v['mae_ms'] for m,v in out['synthetic_controls'][c]['unseen_motif'].items()} for c in out['synthetic_controls']},
        'F01_chronological_last12_MAE_ms': {c: {m: v['mae_ms'] for m,v in out['conditions'][c]['chronological']['last_12_bars'].items()} for c in 'LMH'},
    }, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
