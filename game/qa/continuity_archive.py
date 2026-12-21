"""Check eight disconnects in two 8v8 rooms on a verified local ZIP."""
from argparse import ArgumentParser
import asyncio
import json
from pathlib import Path
import tempfile

from continuity_load import play
from roundtrip_wire import player_sessions
from trigger_upgrade import extract
from verify_web_package import DLL, environment, hashes, local_game


def rehearse(manifest, work):
    installation = work/'game'
    preview, expected = extract(manifest, installation)
    assert expected[DLL] == preview['serverSha256']
    results = []
    with local_game(work, installation, environment(work)) as connection:
        url = 'http://127.0.0.1:' + str(connection.port)
        profiles = list(player_sessions(url))
        for mode, code in [('casual','COIL-CUP'),('gun-game','COIL-RUN')]:
            case = asyncio.run(play(url, profiles, mode, code))
            assert sum(case['finalSequences']) == 104
            results.append(case)
            print(mode, 'two teams returned twice, 104 shots confirmed', flush=True)
    assert hashes(installation) == expected
    return dict(commit=preview['commit'], archiveSha256=preview['sha256'],
                assembly=expected[DLL], cases=results, installationUnchanged=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    with tempfile.TemporaryDirectory() as directory:
        result = rehearse(args.manifest, Path(directory).resolve())
    args.output.write_bytes((json.dumps(result, indent=2)+'\n').encode())
