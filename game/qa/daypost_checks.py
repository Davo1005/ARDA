"""Compare Crestmail with Daypost, a change to two Parallax story cameras."""
from base64 import b64decode
from hashlib import sha256
from unittest.mock import patch

import crestmail_checks as previous
import goldtrace_checks as suite
from goldspoke_checks import stations as fixed_stations
from goldtrace_checks import BOTH, WORLD, digest


BASELINE = suite.ARCHIVE / 'crestmail/checks/regression.json'
SCRIPT = 'frontline-tour.js'
SCRIPT_HASH = '1e9d241489a1164352d99ab03ddc63b433564d0ab626cd6d5395707789b19671'


def client(folders, urls, recorded, prior, revisions):
    with patch.multiple(previous, SCRIPT=SCRIPT, SCRIPT_HASH=SCRIPT_HASH, PLATES={}):
        report = previous.client(folders, urls, recorded, prior, revisions)
    before, after = [(p / 'wwwroot' / SCRIPT).read_text(encoding='utf8') for p in folders]
    # Apart from the overview flag, retain each stop's position, text and all puzzle logic.
    declaration = ("    // Keep the dial and its one o'clock gap in view. The next stop restores the chosen zoom.\n"
                   "    const radio={...crew,overview:true};\n")
    assert after.count(declaration) == 1
    restored = after.replace(declaration, '')
    report['overview'] = ['letter', 'clear']
    for key in report['overview']:
        call = f'stop(radio,"{key}",'
        assert restored.count(call) == 1
        restored = restored.replace(call, f'stop(crew,"{key}",')
    assert restored == before
    return report


def geometry_report(read, revisions, reference):
    before, after = [read(tag + '-geometry') for tag in BOTH]
    assert before == after and before.keys() == revisions.keys()
    for world, row in before.items():
        assert row.pop('revision') == revisions[world][0] == revisions[world][1]
        meshes = row.pop('details')
        if world == WORLD:
            assert row == reference['after']
            assert sum(m[3] for m in meshes) == reference['vertices']['sector'][1]
            case, = [m for m in meshes if m[0] == 'frontline-salvage']
            assert case[:3] == reference['changedMesh'][1] and case[3] == reference['vertices']['mesh'][1]
        else:
            assert row == reference['unchanged'][world] and meshes is None
    totals = {k: sum(row[k] for row in before.values()) for k in ('meshes', 'faces', 'instances')}
    assert totals == reference['totals']
    return dict(unchanged=before, changedMesh=[], totals=totals)


def dish_readback(read, reference):
    before, after = [read(tag + '-dish') for tag in BOTH]
    assert before == after
    result = dict(pose=before['config'], maskSha256=digest(before['masks']), ticks=15)
    assert all(value == reference[k] for k, value in result.items())
    for mode in ('WebGL', 'Canvas'):
        frames = [b64decode(s) for s in before['colour']['samples'][mode]]
        assert all(len(f) == 4 * 480 * 270 for f in frames)
        hashes = [sha256(f).hexdigest() for f in frames]
        assert hashes == reference[mode]['hashes'][2:] == before['colour']['frames'][mode]
        count = len(suite.changed(*frames))
        assert count == reference[mode]['targetPixels'] > 0
        result[mode] = dict(targetPixels=count, changedTarget=0, paintPixels=0,
                            occupiedChanges=0, overlap=0, hashes=hashes + hashes)
    return result


def stations(read, recorded):
    nav = {tag: {r['world']: r for r in read(tag + '-nav')['results']} for tag in BOTH}
    result = fixed_stations(read, nav, set())
    reference = recorded['stations']
    assert result['beforeSha256'] == result['afterSha256'] == reference['afterSha256']
    pixels = suite.actor_readback(read)
    assert all(not p['paintPixels'] for p in pixels.values())
    return dict(result, unchangedRgba=result['staticRgba'], changedStatic=[], readback=pixels,
                matchedColour={mode: result['colourPerRenderer'] for mode in pixels},
                listeningDish=dish_readback(read, reference['listeningDish']))


if __name__ == '__main__':
    with patch.multiple(suite, BASELINE=BASELINE, GEOMETRY=previous.GEOMETRY,
                        actor_capture=previous.actor_capture, local_report=previous.local_report,
                        client=client, geometry_report=geometry_report, stations=stations):
        suite.main()
