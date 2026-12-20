"""Check the existing poster tour, press controls and saved print after the lane repaint."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops

PREVIOUS = Path(__file__).resolve().parents[1]/'verification'/'arda-worlds'/'imprint'


def read(folder, name):
    return json.loads((folder/(name+'.json')).read_bytes())


def main(before, after, press, dest):
    earlier = read(PREVIOUS,'register')
    runs = read(before,'register')
    assert runs == read(after,'register')
    for run in runs:
        assert not run['errors'] and len(run['visits']) == 33
        for visit in run['visits']:
            visit.pop('file',None)
        del run['errors'],run['touchEmulation']
    assert earlier['runs'] == runs
    saved = []
    new_runs = read(press,'tour')
    for left, right in zip(read(PREVIOUS/'story','tour'),new_runs,strict=True):
        assert left['revision'] == earlier['current']
        for key in ('mode','width','motion','visits','errors'):
            assert left[key] == right[key], key
        for source, next_card in zip(left['cards'],right['cards'],strict=True):
            def controls(card):
                return {k:v for k,v in card.items() if k!='sha256'}
            assert controls(source) == controls(next_card) and next_card['exactFrame']
            old_image = PREVIOUS/'story'/source['file']
            image = press/next_card['file']
            for path, card in ((old_image,source),(image,next_card)):
                assert hashlib.sha256(path.read_bytes()).hexdigest() == card['sha256']
            a = Image.open(old_image).convert('RGB')
            b = Image.open(image).convert('RGB')
            assert a.size == b.size
            delta = ImageChops.difference(a,b).getbbox()
            # The paint is visible at the right of the sheet, beyond the cabinet.
            if delta:
                assert delta[0] >= .9*a.width, (delta, a.width)
            saved.append(dict(**next_card,before=source['sha256'],changedBounds=delta,dimensions=a.size))
    assert len(new_runs) == 6 and len(saved) == 3
    assert {r['revision'] for r in new_runs} == {new_runs[0]['revision']}
    report = dict(earlier=earlier['current'],current=new_runs[0]['revision'],
                  posterVisits=sum(len(r['visits']) for r in runs),
                  pressVisits=sum(len(r['visits']) for r in new_runs), postcards=saved)
    dest.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Matched',report['posterVisits'],'poster visits and',report['pressVisits'],'hand press visits')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','press','dest'):
        cli.add_argument(arg,type=Path)
    opts=cli.parse_args()
    main(opts.before,opts.after,opts.press,opts.dest)
