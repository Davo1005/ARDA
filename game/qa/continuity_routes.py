"""Repeat server pursuits while checking each release's independently versioned artwork."""
import argparse
import json
from pathlib import Path

from roundtrip_chase import check, compare


def exercise(before, after, scratch):
    reports = Path(__file__).resolve().parents[1]/'verification/arda-worlds'
    samples = []
    for publication, label, folder in [(before,'roundtrip','first'), (after,'continuity','final')]:
        sample = check(publication.resolve(), scratch/folder)
        versions = json.loads((reports/label/'release.json').read_bytes())['worlds']
        for row in sample['rows']:
            assert row.pop('mapRevision') == versions[row['world']]
        samples.append(sample)
    compare(*samples, scratch)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before','after','scratch'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    exercise(args.before, args.after, args.scratch.resolve())
