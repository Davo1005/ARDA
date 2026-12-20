"""Cross both server DLLs and both client trees on the 47 archived Coil Market clocks."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from unittest.mock import patch

import sealcut_rooms as replay


CHECKS = replay.QA.parent / 'verification/arda-worlds/nightpost/checks'


def compare(before, after, scratch):
    reference = CHECKS / 'regression.json'
    previous = json.loads((CHECKS.parents[1] / 'quilltip/checks/rooms.json').read_bytes())
    record = json.loads(reference.read_bytes())
    assert record['referenceSha256'] == previous['reference']
    publications = dict(before=before.resolve(), after=after.resolve())
    # Use the archived Quilltip clocks and bind the report to this release.
    with patch.object(replay, 'REGRESSION', reference):
        report = replay.compare(publications, scratch.resolve(), record)
    assert report['reference'] == sha256(reference.read_bytes()).hexdigest()
    assert report['windows'] == 188 and len(report['schedules']) == 47
    for key in ('crosses', 'map', 'layout', 'fields', 'schedules'):
        assert report[key] == previous[key], key
    for key in ('server', 'sign', 'revisions'):
        assert report[key]['before'] == previous[key]['after'], key
    (scratch / 'rooms.json').write_text(json.dumps(report, allow_nan=False, separators=(',', ':')) + '\n',
                                        encoding='utf8', newline='\n')
    print('Matched 188 rooms to Quilltip', report['crosses'][0]['replaySha256'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after', 'scratch'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    compare(args.before, args.after, args.scratch)
