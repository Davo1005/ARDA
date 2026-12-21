"""Cross Parallax server and web releases on matched Classic and Gun Game clocks."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import product
import json
import random
import subprocess

from reedwax_rooms import NATIVE, PHASES, build, digest
from sealcut_rooms import STEPS as ARCHIVED


ART = 'assets/worlds/observatory/aperture.js'
MODES = ('classic', 'gun-game')
# Keep the same 47 steady, alternating and uneven clocks. Add 17 repeating
# sequences of 41 intervals each, with independent, reproducible timer jitter.
_rng = random.Random(773)
STEPS = ARCHIVED + [[_rng.randint(35, 55) for _ in range(41)] for _ in range(17)]
assert len(STEPS) == len({tuple(v) for v in STEPS}) == 64


def native_source():
    text = NATIVE.replace('gyumri', 'observatory').replace('thread-sign.js', 'aperture.js')
    text = text.replace('"coalclay-qa"', '"encounter-observatory-" + args[3] + "-1"')
    text = text.replace('mode: "gun-game"', 'mode: args[3]')
    text = text.replace(
        'var id = state.GetProperty("gunGame").GetProperty("winnerId").GetString();\n'
        '                winner = Seat(ids[id!]);',
        'winner = args[3] == "classic" ? state.GetProperty("winner").GetString() :\n'
        '                    Seat(ids[state.GetProperty("gunGame").GetProperty("winnerId").GetString()!]);')
    assert 'mode: args[3]' in text and 'args[3] == "classic"' in text and ART in text
    return text


def compare(root, folders, record):
    """Hold the clock and seats fixed while changing one publication component at a time."""
    root.mkdir(parents=True, exist_ok=True)
    paths = dict(zip(PHASES, folders, strict=True))
    revisions = dict(zip(PHASES, record['stations']['revisions']['observatory'], strict=True))
    signs = dict(zip(PHASES, record['client']['changed'][ART], strict=True))
    source = root / 'rooms.cs'
    source.write_text(native_source(), encoding='utf8', newline='\n')
    clocks = root / 'clocks.json'
    clocks.write_text(json.dumps(STEPS), encoding='utf8')

    def compile_server(tag):
        assert sha256((paths[tag] / 'PrismYard.Server.dll').read_bytes()).hexdigest() == record['assemblies'][tag]
        return build(root / tag, paths[tag], [source])

    def replay(key):
        mode, binary, web = key
        output = root / ('-'.join(key) + '.json')
        subprocess.run(['dotnet', built[binary], paths[web], clocks, output, mode], check=True)
        data = json.loads(output.read_bytes())
        assert data.pop('server') == record['assemblies'][binary]
        assert data.pop('mapRevision') == revisions[web] and data.pop('sign') == signs[web]
        assert [r['steps'] for r in data['tests']] == STEPS
        return data

    with ThreadPoolExecutor(max_workers=4) as pool:
        built = dict(zip(PHASES, pool.map(compile_server, PHASES), strict=True))
        keys = list(product(MODES, PHASES, PHASES))
        rows = dict(zip(keys, pool.map(replay, keys), strict=True))

    result = dict(rooms=len(keys) * len(STEPS), clocks=len(STEPS), clockSha256=digest(STEPS),
                  fields=['botHits', 'hostHits', 'users', 'firstImpact', 'finished', 'winner'])
    for mode in MODES:
        same = rows[mode, 'before', 'before']
        hashes = {}
        for binary, web in product(PHASES, PHASES):
            # Includes tick-by-tick motion hashes, impact times and participants.
            run = rows[mode, binary, web]
            assert run == same, (mode, binary, web)
            hashes[f'{binary}/{web}'] = digest(run)
        tests = same['tests']
        assert all(r['playing'] and r['users'] and r['ticks'] for r in tests)
        assert all(r['botHits'] + r['hostHits'] == len(r['events']) for r in tests)
        histograms = {field: dict(sorted(Counter(r[field] if r[field] is not None else 'unfinished' for r in tests).items()))
                      for field in ('botHits', 'hostHits', 'users', 'winner')}
        result[mode] = dict(crosses=hashes, distribution=histograms,
                            outcomes=[[r[k] for k in result['fields']] for r in tests])
    return result
