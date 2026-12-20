"""Play or verify the six Salt Archive survey and orchard control runs."""
import argparse
import hashlib
import json
from pathlib import Path

from wellmark_tour_check import run, sync_playwright

CASES = [(320,False,False), (1120,False,True), (320,True,False),
         (1120,True,False), (1120,False,False), (320,False,True)]


def verify(path):
    runs = json.loads((path/'runs.json').read_bytes())
    assert len(runs)==len(CASES)
    for expected, data in zip(CASES,runs):
        assert (data['width'],data['mode']=='canvas',data['motion'])==expected
        assert not data['errors'] and len(data['visits'])==40
        assert {step['stage'] for step in data['visits']}=={
            'map','wrong','water','packets','sealed','wheel','harvest'}
        for name,sha in data['photos'].items():
            assert hashlib.sha256((path/name).read_bytes()).hexdigest()==sha
        if data['motion'] or expected==(320,False,False):
            for key,label in [('postcard','Well restored'),('orchard','First harvest')]:
                image=data[key]
                assert image['exactFrame'] and image['caption']==label
                assert hashlib.sha256((path/image['file']).read_bytes()).hexdigest()==image['sha256']
    print('Verified all 240 states and six exact postcards')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    cli.add_argument('--url',help='Run all six cases and write new pictures before verifying')
    args=cli.parse_args()
    if args.url:
        args.output.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            runs=[run(browser,args.url,args.output,*case,orchard=True) for case in CASES]
        (args.output/'runs.json').write_bytes((json.dumps(runs,ensure_ascii=False,indent=2)+'\n').encode())
    verify(args.output)
