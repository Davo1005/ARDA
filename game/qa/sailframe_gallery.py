"""Build or check the offline Sailframe gallery using the recorded measurements."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
from sailframe_times import HERE, report


def generate():
    with gzip.open(HERE / 'times.json.gz', 'rt') as data:
        raw = json.load(data)
    summary = report(raw)
    photos = json.loads((HERE / 'views/comparison.json').read_bytes())
    if any(summary['revisions'][s] != item['mapRevision'] for s, item in photos['editions'].items()):
        raise ValueError('Capture and measurement builds differ')
    entries = {}
    for name, pair in photos['rows'].items():
        before, after = pair['before'], pair['after']
        path = HERE / 'views' / after['file']
        if (before['sha256'] != after['sha256'] or before['wet'] != after['wet'] or
                hashlib.sha256(path.read_bytes()).hexdigest() != after['sha256']):
            raise ValueError(name)
        item = entries[name] = dict(file=after['file'], rain=after['rain']['pixels'],
                                   actor=after.get('actor', {}).get('strong'))
        if name in summary['measurements']:
            runs = [r for r in raw['runs'] if f"{r['mode']}-{r['width']}-{r['pose']}" == name]
            for tag in ('before', 'after'):
                rows = [row for r in runs if r['edition'] == tag for row in r['rows']]
                item[tag] = [[row[i] for row in rows] for i in (0, 1)]
                if len(rows) != 72:
                    raise ValueError(name)
    if len(entries) != 28:
        raise ValueError('Photo coverage')
    return ('const measurements=' + json.dumps(entries, separators=(',', ':')) + ';\n').encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    path = HERE / 'samples.js'
    content = generate()
    if parser.parse_args().verify:
        if path.read_bytes() != content:
            raise ValueError('Gallery data differs')
        print('Verified photographs and both timing series for every camera.')
    else:
        path.write_bytes(content)
