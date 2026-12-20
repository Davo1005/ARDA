"""Refresh current Sector atlas plates and retain the historical camera pairs."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

from glint_capture import FRAME, LOAD, OPEN, VIEWS, sync_playwright, write, write_catalogue


def refresh(url, previous, output, keys):
    ledger = json.loads(previous.read_bytes())
    if ledger['resolution'] != [960, 540] or ledger['timeMs'] != 4500:
        raise ValueError('Expected the original atlas format')
    sectors = ledger['sectors']
    if not keys or not set(keys).issubset(sectors):
        raise ValueError('Choose at least one known sector')
    plates = output/'sectors'
    plates.mkdir(parents=True, exist_ok=True)
    load = LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
    # Some sectors supply a skyline on the scene without a separate art layer.
    load = load.replace('view.art.skyline', 'view.art?.skyline')
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=960, height=540))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        for key in keys:
            sector = sectors[key]
            sector['after'] = page.evaluate(load, key)
            views = page.evaluate(VIEWS, key)
            for pose, entry in zip(views, sector['poses'], strict=True):
                if pose != {k: v for k, v in entry.items() if k != 'photos'}:
                    raise ValueError(f"Historical viewpoint changed for {key} at {entry['name']}")
                image = entry['photos']['now']
                filename = image['file']
                if filename != Path(filename).name or not filename.endswith('-now.webp'):
                    raise ValueError(filename)
                encoded, colours = page.evaluate(FRAME, dict(pose=pose, modern=True))
                data = base64.b64decode(encoded)
                image.update(colours=colours, sha256=hashlib.sha256(data).hexdigest())
                (plates/filename).write_bytes(data)
                print(key, filename, image['sha256'][:12])
    write_catalogue(ledger, plates)
    write(output/'atlas.json', ledger)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('previous', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('keys', nargs='+')
    args = parser.parse_args()
    refresh(args.url, args.previous, args.output, args.keys)
