"""Exercise the verified local web archive with 16 independent loopback clients."""
from argparse import ArgumentParser
import asyncio
import json
from pathlib import Path
import tempfile

import psutil
from roundtrip_wire import measure, player_sessions
from trigger_upgrade import extract
from verify_web_package import DLL, environment, hashes, local_game


def check(report, work):
    installed = work/'game'
    identity, original = extract(report, installed)
    assert original[DLL] == identity['serverSha256']
    results = []
    with local_game(work, installed, environment(work)) as game:
        url = 'http://127.0.0.1:' + str(game.port)
        server, = [p for p in psutil.Process().children()
                   if DLL in p.cmdline() and Path(p.cwd()).resolve() == installed.resolve()]
        sessions = list(player_sessions(url))
        cases = [('casual', 'tokyo'), ('gun-game', 'tokyo'),
                 ('zone-control', 'opal-viaduct'), ('zone-control', 'cinder-library'),
                 ('relay-run', 'opal-viaduct')]
        for i, (mode, world) in enumerate(cases):
            assert mode in identity['modes']
            sample = asyncio.run(measure(url, sessions, server, mode, i, True, world))
            sample["world"] = world
            results.append(sample)
            print(mode, sample['accepted'], sample['medianRatio'], flush=True)
    assert hashes(installed) == original
    return dict(commit=identity['commit'], archiveSha256=identity['sha256'],
                server=original[DLL], samples=results, installationUnchanged=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('verification', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    with tempfile.TemporaryDirectory() as directory:
        record = check(args.verification, Path(directory).resolve())
    args.out.write_bytes((json.dumps(record, indent=2) + '\n').encode())
