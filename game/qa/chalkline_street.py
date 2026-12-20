"""Photograph the clinic from the approach, the shelter and the signal platform."""
from argparse import ArgumentParser
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from bluewire_views import capture, write
from glasswing_views import views


def compare(before, after):
    with Image.open(before) as a, Image.open(after) as b:
        difference = ImageChops.difference(a.convert('RGB'), b.convert('RGB'))
    red, green, blue = difference.split()
    histogram = ImageChops.lighter(ImageChops.lighter(red, green), blue).histogram()
    return dict(bounds=difference.getbbox(), changed=sum(histogram[1:]),
                strong=sum(histogram[32:]), peak=max(i for i, n in enumerate(histogram) if n))


def shoot(before, after, folder):
    poses = views()
    for unused in ('tie', 'end', 'fan'):
        del poses[unused]
    with sync_playwright() as driver, driver.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        old, left = capture(browser, before, folder/'before', poses)
        new, right = capture(browser, after, folder/'after', poses)
    assert old['mapRevision'] != new['mapRevision']
    assert left['found'].keys() == right['found'].keys()
    different = [k for k in left['found'] if left['found'][k] != right['found'][k]]
    assert different == ['fanlight-frame']
    frame = [side['found']['fanlight-frame'] for side in (left, right)]
    assert [r[0] for r in frame] == [604, 604]
    assert left['bounds'] == right['bounds'] and left['faces'] == right['faces'] == 310
    photos = {}
    for filename in old['files']:
        photos[filename] = compare(folder/'before'/filename, folder/'after'/filename)
        print(filename, photos[filename])
    for mode in ('canvas', 'webgl'):
        for name in ('porters', 'wall', 'northbound', 'signal'):
            assert photos[f'{name}-{mode}.webp']['strong'] > 10
        for edition in (old, new):
            assert edition['files'][f'signal-{mode}.webp'] != edition['files'][f'half-lit-{mode}.webp']
    write(folder/'comparison.json', dict(poses=poses, editions=dict(before=old, after=new),
          photos=photos, frame=frame, bounds=left['bounds'], meshes=len(left['found'])))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    shoot(args.before, args.after, args.output)
