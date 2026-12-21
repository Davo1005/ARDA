"""Replay the local Safestop A/B schedule using one fresh server and disposable profiles."""
import argparse
import asyncio
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, sleep, time_ns

import psutil
from relaybench_pair_verify import ASSEMBLY, PLAN, report
from safestop_rooms import player_sessions, private_build, trial


def run(package, output):
    digest = sha256((package / 'PrismYard.Server.dll').read_bytes()).hexdigest()
    if digest != ASSEMBLY:
        raise ValueError('Use the Safestop server assembly recorded in the benchmark.')
    output.mkdir(parents=True, exist_ok=False)
    capture = dict(assembly=digest, windows=[])
    with private_build(package, output) as url:
        process, = [p for p in psutil.Process().children()
                    if p.name() == 'PrismYard.Server.exe' and p.cmdline()[-1] == url]
        sessions = list(player_sessions(url))
        # The second batch is outside both 20/minute identity write quotas.
        next_batch = perf_counter() + 62
        for index, (count, mode, measured) in enumerate(PLAN, 1):
            if count == 2 and len(sessions) == 16:
                sleep(max(0, next_batch - perf_counter()))
                sessions.extend(player_sessions(url))
            assert len(set(sessions)) == 16 * count
            record = asyncio.run(trial(url, sessions, process, index, count, True,
                                       compressed_seats=15 if mode == 'mixed' else 0))
            capture['windows'].append(dict(count=count, mode=mode, measured=measured, **record))
            (output / 'timing.json').write_bytes(json.dumps(capture).encode())
            print(index, 'measured' if measured else 'warmup', count, mode,
                  record['elapsedMs'], 'ms', record['serverCpuMs'], 'CPU ms', flush=True)
    (output / 'summary.json').write_bytes((json.dumps(report(capture), indent=2) + '\n').encode())
    print('Verified replay in', output)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('--out', type=Path, default=Path('.local-check/relaybench') / f'pairs-{time_ns()}',
                        help='New scratch directory for timing.json and summary.json')
    args = parser.parse_args()
    run(args.package.resolve(), args.out.resolve())
