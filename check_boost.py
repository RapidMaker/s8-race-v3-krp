#!/usr/bin/env python3
"""Read fresh game telemetry; never send controls or change running game files."""
import argparse
import csv
import json
from pathlib import Path
import time


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--game-dir', type=Path, required=True)
    ap.add_argument('--seconds', type=int, default=60)
    ap.add_argument('--report', type=Path, default=Path('runtime-check.json'))
    args = ap.parse_args()
    if not 5 <= args.seconds <= 300:
        ap.error('--seconds: 5..300')
    status = args.game_dir/'plugins/s8_boost_status.csv'
    seen = set()
    samples = []
    baseline = boost = 0
    deadline = time.monotonic() + args.seconds
    print('Na prostej: pelny gaz bez A przez 2-3 s, potem z A przez 2 s. Odczyt bez sterowania gra.', flush=True)
    while time.monotonic() < deadline:
        try:
            with status.open(newline='') as f:
                row = next(csv.DictReader(f))
            row = {k: int(v) for k,v in row.items()}
            key = row['process_id'], row['tick_ms']
            if not seen:
                seen.add(key)  # Ignore the initial row; it could belong to an old process.
            elif key not in seen:
                seen.add(key)
                samples.append(row)
                valid = row['selected'] and row['running'] and row['input_valid'] and row['raw_permille'] > 950
                if valid and not row['button'] and row['expected_permille'] < 950:
                    baseline += abs(row['actual_permille'] - row['expected_permille']) < 60
                if valid and row['active'] and row['expected_permille'] > 950 and row['actual_permille'] > 950:
                    boost += 1
        except (OSError, ValueError, TypeError, KeyError, StopIteration, csv.Error):
            pass  # The writer replaces its small CSV; retry an incomplete read.
        if baseline >= 2 and boost >= 2:
            break
        time.sleep(.25)
    result = {'baseline_delivered': baseline >= 2, 'boost_delivered': boost >= 2,
              'fresh_samples': len(samples), 'samples': samples,
              'note': 'Kontrola wejscia gazu, nie pomiar mocy na kolach ani pelny test resetu okrazenia.'}
    args.report.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    if result['baseline_delivered'] and result['boost_delivered']:
        print('OK: gra odbiera gaz bazowy oraz boost po nacisnieciu A.')
    else:
        raise SystemExit('Brak kompletnego potwierdzenia. Sprawdz raport, aktywny kart, fokus okna i przypisanie gazu.')


if __name__ == '__main__':
    main()
