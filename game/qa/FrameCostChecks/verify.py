"""Recompute median per-socket times from a FrameCostChecks recording."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median

RECORD = Path(__file__).resolve().parents[2] / 'verification/arda-worlds/dispatchcheck/frames/results.json'
parser = ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path, nargs='?', default=RECORD)
args = parser.parse_args()
if not __debug__:
    raise SystemExit("Enable assertions.")
text = args.source.read_text(encoding='utf8')
if args.source.resolve() == RECORD:
    assert sha256(text.encode()).hexdigest() == '1ea6fcd61fa476bdeeba0c59ca6bfb65d5cc1ad45ec1f2131b4c0f8a947918fd'
data = json.loads(text)
assert data['assembly'] == 'fbda5cf4cc826dcee759941ebc96b9902af6fd074fc5ab199a73c639f645e435'
assert data['privacyFlags'] and data['peerDecode'] and data['worldKey'] == 'tokyo'
assert 4096 < data['publicBytes'] < data['privateBytes'] < 65536
variants = (0, 15, 14, 13, 12, 11, 10, -15)
assert len(data['rows']) == 96
assert [(r['count'], r['pass'], -r['bits'] if r['privateFrame'] else r['bits']) for r in data['rows']] == [
    (n, p, v) for n in (1, 16) for p in range(1, 7)
    for v in (variants if p % 2 else reversed(variants))]
print('sockets mode bytes median_us min_us max_us managed_B_per_frame')
for count in (1, 16):
    for variant in variants:
        rows = [r for r in data['rows'] if r['count'] == count and r['bits'] == abs(variant)
                and r['privateFrame'] == (variant < 0)]
        assert [r['pass'] for r in rows] == list(range(1, 7))
        size, = {r['bytes'] for r in rows}
        if variant > 0:
            assert 0 < size < data['publicBytes']
        else:
            assert size == data['publicBytes' if variant == 0 else 'privateBytes'] + 4
        assert all(r['frames'] == 2048 and r['allocated'] >= 0 and
                   math.isfinite(r['us']) and r['us'] > 0 for r in rows)
        elapsed = [r['us'] / r['frames'] for r in rows]
        managed = median(r['allocated'] / r['frames'] for r in rows)
        print(count, 'marker' if variant < 0 else variant or 'plain', size,
              *(round(x, 3) for x in (median(elapsed), min(elapsed), max(elapsed), managed)))
