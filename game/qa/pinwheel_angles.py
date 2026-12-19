"""Recover the two disjoint sets of hidden A8 shots from the sealed Pinwheel measurements."""
import argparse
import json
from pathlib import Path


def classify(directory):
    def read(name):
        return json.loads((directory / (name + '.json')).read_bytes())

    shots = read('damage')
    masks = read('coil-masks')
    assert masks['revisions']['after'] == shots['after']['mapRevision']
    frames = masks['maskIds']['after']
    assert set(frames) == {'360-off', '360-on', '334-off', '334-on', '800-off'}
    atlas = masks['maskAtlas']

    def visible(fixture, key):
        sizes = []
        for size, frame in frames.items():
            values = atlas[frame[fixture][key]]
            assert values[3] > 0, (key, size, 'missing unobstructed control')
            if values[0]:
                sizes.append(size)
        return sizes

    def stance(crouched):
        return 'C' if crouched else 'S'

    locker, teammate = [], []
    for hit in shots['after']['damage']:
        pose = hit['pose']
        if (hit['fixture'], pose['shooter'], pose['target']) != ('uniformWayfinder', 'a8', 'c8'):
            continue
        assert hit['victim'] == 'c8'
        stances = stance(pose['shooterCrouched']) + stance(pose['targetCrouched'])
        for index in hit['aimIndices']:
            key = f'a8>c8/{stances}/{index}'
            assert not visible('occupied', key) and not visible('A1only', key)
            duel = visible('duel', key)
            assert duel == visible('omitA1', key)
            sample = dict(pose=key, **shots['aims'][index])
            if duel:
                teammate.append(dict(**sample, visibleWithoutA1=duel))
            else:
                removed = frames['800-off']['withoutRearLocker'][key]
                assert atlas[removed][0] > 0
                locker.append(sample)
    assert (len(locker), len(teammate)) == (31, 23)
    return dict(revision=shots['after']['mapRevision'], angle=shots['angle'],
                stance='Shooter then target. S stands and C crouches.',
                locker=locker, teammate=teammate)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Pinwheel verification directory')
    args = parser.parse_args()
    print(json.dumps(classify(args.directory), indent=2))
