"""Run local timing comparisons sequentially against two unpacked player ZIPs."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess
import sys
import time

QA = Path(__file__).resolve().parent
EVIDENCE = QA.parent/'verification/arda-worlds'
BUILDS = ('pivot', 'halfturn')
# Reverse the second pair so the later package does not always run second.
ORDERS = {'scene': (0, 1, 1, 0), 'reload': (0, 1, 1, 0),
          'interrupt': (1, 0), 'gaps': (1, 0)}
SCRIPTS = {'scene': 'aperture_scene.py', 'reload': 'pivot_reload.py',
           'interrupt': 'aperture_interrupt.py', 'gaps': 'changeover_gaps.py'}


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def run(paths, out, test):
    out.mkdir(parents=True, exist_ok=False)
    records = []
    for index, side in enumerate(ORDERS[test]):
        name = BUILDS[side]
        folder = out/str(index)
        receipt = EVIDENCE/name/'player.json'
        data = json.loads(receipt.read_bytes())
        cmd = [sys.executable, '-B', '-u', str(QA/SCRIPTS[test]),
               str(paths[side]), str(receipt), str(folder)]
        if test == 'reload' and side == 1:
            cmd.append('--warm-resident')
        print(test, index, name, flush=True)
        start = stamp()
        t = time.perf_counter()
        subprocess.run(cmd, check=True)
        duration = round(1000*(time.perf_counter()-t))
        result = json.loads((folder/'summary.json').read_bytes())
        assert result['commit'] == data['commit'] and result['archiveSha256'] == data['sha256']
        records.append(dict(index=index, build=name, start=start, end=stamp(),
                            durationMs=duration, commit=data['commit'], chrome=result['chrome']))
        time.sleep(1)
    (out/'order.json').write_bytes((json.dumps(records, indent=2)+'\n').encode())
    print('Verified', len(records), 'serial runs for', test, flush=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('previous', 'current', 'out'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('tests', choices=list(ORDERS), nargs='+')
    args = parser.parse_args()
    inputs = (args.previous.resolve(), args.current.resolve())
    if not __debug__ or any(args.out.resolve().is_relative_to(p) for p in inputs):
        parser.error('Enable assertions and use a separate output directory.')
    for test in args.tests:
        run(inputs, args.out.resolve()/test, test)
